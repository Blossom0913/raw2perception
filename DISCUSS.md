# 研究讨论：RAW 光子统计到神经形态脉冲编码

> 项目：RAW2Perception  
> 讨论日期：2026-09-27  
> 对应方法：Photon-to-Spike

## 1. 一句话结论

现有 RAW 感知工作主要解决“如何减少或绕过显示型 ISP/sRGB 的信息损失，并直接从 RAW 完成感知”；本项目进一步尝试解决“如何把 RAW 中与光子计数相关的统计结构直接转化为适合事件驱动/神经形态计算的稀疏脉冲表示”。

截至目前，项目已经完成了较系统的领域综述、方法设计和可训练性验证，但还没有证明 Photon-to-Spike 在真实高位深 Bayer RAW 上优于连续 RAW 编码，也没有完成真实神经形态硬件上的能耗验证。

因此，当前最准确的研究定位是：

> 一个面向真实 RAW 感知的、物理统计启发的 RAW-to-spike 表示研究；当前阶段已验证端到端训练可行，但核心性能增量仍待严格实验确认。

---

## 2. 为什么相关工作关注绕过 sRGB/ISP？

这里的“绕过 sRGB”不应理解为 sRGB 对所有任务都无用，也不应作为本项目的主要创新。sRGB 在正常光照、显示、离线图像处理和预训练模型兼容方面仍然非常重要。

真正的问题是：sRGB/ISP 是为显示与摄影设计的，而不是为保留全部传感器观测统计设计的。传统链路通常包括：

```text
RAW → 黑电平校正 → 白平衡 → 去马赛克 → 降噪
    → 色彩变换 → 色调映射 → gamma → 量化/压缩 → sRGB
```

在低光、高动态范围、极低延迟或低功耗场景中，这条链路可能造成：

- 高位深和动态范围被压缩，例如 12/14-bit 到 8-bit；
- 线性光响应被 gamma、tone mapping 等非线性变换重排；
- 光子噪声、读出噪声和量化噪声被 ISP 操作混合；
- 传感器到 ISP、内存和 GPU/NPU 之间产生额外数据搬运；
- 为了完成感知而先生成完整的显示图像，带来额外延迟和功耗。

因此更准确的表述是：

> 在低光、HDR、跨传感器和端侧神经形态计算场景中，应减少对完整显示型 ISP 的依赖，而不是宣称 sRGB 普遍没有价值。

对于 Photon-to-Spike，绕过完整 sRGB/ISP 的特殊意义在于：只有这样，脉冲编码才有机会建立在 RAW 的黑电平、增益、位深和光子计数近似上，而不是对已经经过显示变换的 RGB 图像进行任意随机编码。

---

## 3. 相关工作已经解决到什么程度？

### 3.1 RAW 直接感知已经被证明可行

RAW 在低光、极端曝光和高动态范围条件下的感知价值已经有多项工作支持。项目调研覆盖 43 篇论文，涉及检测、分割、关键点、深度、SLAM、恢复、视频、3D、跨传感器和事件-RAW 融合。

代表性结果包括：

- 低光实例分割中 RAW 相比 sRGB 有约 3.5 AP 的提升；
- Dark-ISP 在 LOD 上约 70.4 mAP；
- Dr. RAW 在 LOD 上约 72.1 mAP，并支持多任务参数高效适配；
- RAWild 通过物理引导的 global-local tone mapping 改善跨传感器检测；
- Dark3R 将 RAW 感知拓展到极低光 SfM；
- HDRSplat/LE3D 将 RAW 用于 HDR 3D 重建；
- NEC-Diff 探索事件与 RAW 的互补融合。

所以，本项目不应再把“RAW 比 RGB 保留更多信息”作为主要新颖性。

### 3.2 现有方法已经形成多条路线

1. **轻量任务感知 ISP**：GenISP、Dark-ISP、RAM。  
   用轻量、可微、任务驱动的 ISP 替代传统 ISP。

2. **RAW 适配器和参数高效调优**：RAW-Adapter、Dr. RAW。  
   用 sensor prior、LoRA、输入/模型级适配器复用预训练骨干。

3. **RAW-native 感知**：BayerDetect、RawSeg、LIS、Bayer keypoint/depth、Dark3R。  
   直接利用 Bayer/RAW 结构设计感知网络。

4. **跨传感器泛化**：Dr. RAW、RAWild、MERIT。  
   处理位深、光谱响应、曝光和传感器噪声造成的 domain gap。

5. **RAW 恢复、扩散、状态空间与 3D**：DiffuseRAW、RDDM、MambaRaw、RawNeRF、HDRSplat、LE3D。  
   研究 RAW 的生成式恢复、4K 长程建模和 HDR 3D 表示。

这些工作说明领域已经从“RAW 能不能用于感知”进入“如何统一、泛化、低延迟和低功耗地使用 RAW”的阶段。

---

## 4. 本项目试图解决的不同增量

### 4.1 从 RAW 到脉冲，而不是 RAW 到 RGB-like 特征

现有 RAW 方法多数输出连续特征：

```text
RAW → RGB-like/ISP feature → ANN
```

本项目提出：

```text
RAW photon count → spike train → SNN frontend → rate readout → ANN detector
```

设计的核心编码为：

```text
x'  = (x - black_level) / gain
λ   = clip(x' / 2^bit_depth, 0, 1)
s_t ~ Bernoulli(λ)
```

其主张不是“首次使用 SNN”，而是：

> 用 RAW 的校准强度和光子计数启发的统计结构定义脉冲发放率，而不是对普通 RGB 图像采用任意 rate/latency 编码。

### 4.2 将 LIF 时间积累解释为统���积分和潜在去噪

如果不同时间步的脉冲是对同一光强的随机采样，那么 rate readout 的方差理论上随时间步增加而下降。LIF 由此承担两种功能：

- 事件驱动的稀疏特征提取；
- 对随机观测进行时间积分。

因此需要验证的不只是 mAP，还包括：

- rate 是否保持无偏或近似无偏；
- feature SNR 是否随 T 呈合理趋势；
- T=1/4/8/16 是否形成可重复的性能变化。

### 4.3 SNN 前端 + ANN 后端是有意的工程折中

本项目不是首先发明一个完整 SNN 检测器，而是让 SNN 只承担 RAW 前端，将 rate-coded feature 交给成熟的 ANN detector。

这样可以把问题拆分为：

1. Photon-to-Spike 和 SNN 前端是否能学习有用表示；
2. 这些表示是否能被标准 ANN 检测器使用；
3. 计算是否能从 MAC 转化为稀疏 AC 并映射到神经形态硬件。

这比同时引入 SNN 检测头、FPN、box regression 和硬件部署更容易定位因果。

### 4.4 贡献必须由消融实验而不是总模型结果定义

核心对照应包括：

- Direct RAW → ANN；
- μ-law RAW → ANN；
- Bernoulli encoding → ANN；
- Direct RAW → SNN；
- Bernoulli RAW → SNN；
- T=1/4/8/16；
- fixed LIF vs learnable LIF；
- DoG center-surround vs plain convolution；
- equal-capacity calibration。

只有这样才能区分收益到底来自：

- 物理启发的编码；
- SNN 的时间积分；
- center-surround 先验；
- 更强的前端容量；
- 或普通的输入校准。

---

## 5. 8-bit RAW-like 场景的限制

当前本地实验使用的 LOD 数据是 8-bit 去马赛克 RGB PNG，经重马赛克打包成 RGGB 四通道，而不是完整的 12/14-bit 原始 Bayer CR2。

这意味着它仍然可以用于验证：

- surrogate gradient 是否能穿过完整 SNN 前端；
- firing rate 和膜电位是否稳定；
- SNN 与 ANN detector 是否能连接；
- 低光输入上的脉冲行为。

但它不足以充分验证：

- 高位深动态范围是否被利用；
- RAW 的真实光子统计是否被利用；
- Poisson-inspired 编码是否优于连续编码；
- 真实 sensor metadata 对编码的作用。

随机脉冲不能恢复已经被 8-bit 量化丢掉的信息。若每个像素仅使用 T=4 个 Bernoulli 样本，单像素 rate 只有 5 个可能取值，也可能比原始 8-bit 表示更粗糙。因此，在 8-bit 数据上，当前方法最多应表述为：

> 在受限 RAW-like 输入上验证 calibrated signal-to-spike 前端的可训练性，而不是验证完整的光子统计保真��。

---

## 6. 已有实验告诉我们的事实

### 6.1 Phase 0：SNN 可训练性成立

Phase 0 在合成和低光数据上显示：

- loss 持续下降；
- 所有 SNN 层梯度均非零；
- firing rate 处于有效区间；
- 膜电位没有长期饱和；
- 检测/分类梯度可以穿过 encoder、center-surround、SEW-ResNet 和 LIF。

这回答了第一个 Gate：

> 完整 SNN 前端不是不可训练的。

但 Phase 0 也显示，在真实 8-bit LOD 上，SNN 与 μ-law 基线的优势只有约 2 个百分点，不能据此证明物理编码优势。

### 6.2 Phase 1：检测梯度可行，但性能竞争力未成立

在本地 MPS 降级设置（128×128、8-bit RAW-like、较小 batch、较短训练、frozen R50）下：

| 系统 | 15 epoch | 40 epoch |
|---|---:|---:|
| SNN frontend | 5.96% mAP | 10.11% mAP |
| Direct control | 20.74% mAP | 25.01% mAP |

延长训练后两者都提升，但差距仍约 15 个百分点。这说明问题不只是“训练不够”，而更可能是：

- 8-bit 输入削弱了高动态范围优势；
- 128×128 分辨率损失了小目标信息；
- T=4 的脉冲表示容量不足；
- calibration 层容量低于 Direct stem；
- frozen R50 对 RGB-like 连续输入已经相当鲁棒。

因此目前的正确结论是：

> 检测损失可以通过 SNN 前端收敛，并产生非平凡 mAP；但 Photon-to-Spike 尚未在准确率—效率 Pareto 上优于连续前端。

### 6.3 需要保留的工程教训

实验已经暴露并修复了多个重要问题：

- frozen backbone 中使用 `no_grad()` 会切断上游可训练模块的梯度；应使用 `requires_grad_(False)`；
- FCOS/ltrb 回归头线性输出负值会造成框反转和 GIoU 死梯度；需使用 softplus/exp 或合理初始化；
- 验收阈值必须严格区分 fraction 与 percent；
- 评估状态必须在 batch 之间重置 SNN 膜电位；
- 训练曲线和 mAP 必须从真实 forward/evaluation 得到，不能以假设结果代替。

---

## 7. 对研究主张的重新限定

当前不应声称：

- 首次实现 RAW 感知；
- 首次绕过 ISP；
- 已经证明 RAW 光子统计到脉冲的优势；
- 已经实现真实 460× 能耗降低；
- 已经在真实神经形态芯片上部署。

当前可以合理声称：

1. 提出一个将校准 RAW 强度映射为随机脉冲率的 Photon-to-Spike 表示假设；
2. 构建 SNN RAW frontend + ANN detector 的混合架构；
3. 证明 focal/GIoU 检测损失可以通过完整 SNN 前端的 surrogate gradient 训练；
4. 建立用于区分编码、时间积分、center-surround 和前端容量的实验协议；
5. 为后续真实高位深 RAW 和神经形态硬件验证定位了明确的瓶颈。

---

## 8. 设计合理性与需要警惕的地方

### 合理性

- RAW 与 SNN 都面向低层、连续、带噪的传感器观测；
- Bernoulli spike rate 可以作为 RAW 强度的随机表示；
- LIF 的时间积分与低光下的证据累积有统计上的对应；
- center-surround 可以抑制均匀区域、增强边缘并提高稀疏性；
- SNN 前端 + ANN 后端能隔离表示学习问题与检测头问题。

### 需要警惕

- RAW 像素是曝光窗口内的计数，Bernoulli 序列不等同于真实光子到达时间序列；
- 简单的 `x / 2^bit_depth` 不一定是可靠的 photon rate calibration；
- 8-bit 重马赛克数据不能支撑强物理结论；
- 采样随机性可能增加噪声，而不是自动产生去噪；
- 理论 AC/MAC 能耗不是实际硬件功耗；
- 若不做容量对齐，Direct control 可能只是因为前端更强而获胜。

更稳妥的术语是：

> physics-inspired / photon-statistics-grounded encoding

除非补充完整的传感器噪声、增益、量化和采样统计推导，否则不宜使用过强的“物理等价”表述。

---

## 9. 研究结论

RAW 感知领域解决的是“不要在感知之前无条件地把传感器数据压成显示图像”；本项目要继续推进的是“不要只把 RAW 变成连续 ANN 特征，也尝试把它变成适合事件驱动计算的脉冲特征”。

目前最有价值的下一步不是继续堆叠更复杂的 SNN 结构，而是验证三个因果问题：

1. **位深问题**：Photon-to-Spike 的优势是否只在真实 12/14-bit Bayer RAW 上出现？
2. **编码问题**：Poisson/Bernoulli 是否优于 Direct、μ-law 和确定性 rate 编码？
3. **容量问题**：在前端容量、分辨率、训练预算对齐后，SNN 是否仍然能以更低的稀疏操作成本保持竞争力？

如果这些问题没有得到肯定回答，研究应诚实地收缩为“RAW-like 到 SNN 的可训练性和表示分析”；如果得到肯定回答，才有资格进一步主张 RAW-to-spike 是一种具有实际神经形态部署潜力的感知前端。
