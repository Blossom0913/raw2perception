# 下一步实验方案：验证 Photon-to-Spike 的真实增量

> 项目：RAW2Perception  
> 方案日期：2026-09-27  
> 基于：Phase 0/Phase 1 本地降级实验、`refine-logs/FINAL_PROPOSAL.md`、`experiments/phase1-lod-detection/PHASE1_GATE_VERDICT.md`

## 0. 实验总目标

下一阶段不再首先追求“把 SNN mAP 直接推到 SOTA”，而是分三步回答：

1. **可训练性**：检测损失能否稳定穿过 Photon-to-Spike + SNN 前端；
2. **表示增量**：在容量、分辨率和训练预算对齐后，Poisson/Bernoulli 编码是否比 Direct/μ-law 更有用；
3. **系统增量**：若精度接近连续前端，是否有更高稀疏性、更少 AC/MAC 和更低理论数据移动成本。

原计划的“达到 Dark-ISP 95% mAP”保留为远期目标，不再作为下一轮唯一成败标准。

---

## 1. 重要前置条件：先确认数据形态

### 1.1 数据分层

必须明确建立四个数据层级，并在所有结果中标注来源：

| 数据层级 | 内容 | 研究作用 |
|---|---|---|
| D0 | 8-bit 去马赛克 PNG 重马赛克 RGGB | 仅验证代码、训练和 SNN 稳定性 |
| D1 | 8-bit packed Bayer 或高质量模拟 Bayer | 检查 Bayer 结构本身的影响 |
| D2 | 合成 12/14-bit RAW，带 inverse-ISP 和 Poisson-Gaussian 噪声 | 控制变量验证位深和噪声机制 |
| D3 | 真实 12/14-bit CR2/RAW Bayer，含 metadata | 主结论数据，验证物理编码是否成立 |

### 1.2 数据 Gate

在 D3 数据可用之前，不允许把结果表述为“真实 Photon-to-Spike 优势”。

必须为每张 RAW 记录或恢复：

- black level；
- white level/full well 或有效最大值；
- exposure time；
- ISO/analog gain；
- CFA pattern���
- Bayer 通道顺序；
- bit depth；
- 是否经过 demosaic、gamma 或 tone mapping。

若某字段缺失，编码器必须使用显式的 fallback，并在日志中记录，不能静默假设 `2^bit_depth` 就等于 photon capacity。

---

## 2. Phase A：编码统计验证，不先训练检测器

### 2.1 目标

先验证 Photon-to-Spike 是否在统计意义上表达了输入，而不是把随机性误认为物理性。

### 2.2 编码器版本

实现以下编码器：

- `direct_rate`：连续归一化 RAW；
- `mu_law`：μ-law 连续编码；
- `deterministic_rate`：确定性 rate/脉冲近似；
- `bernoulli_raw`：当前 Bernoulli 编码；
- `poisson_count`：显式 Poisson count-to-spike 采样；
- `calibrated_bernoulli`：使用 black level、gain、exposure、white level 和 per-channel scale 的校准版本。

### 2.3 统计测试

对每个数据层级 D0–D3、每个 Bayer 通道和多个亮度区间，测量：

```text
E[rate] 与目标 λ 的误差
Var(rate) 与 λ(1−λ)/T 的偏差
rate 与 RAW intensity 的单调性
不同 T 下的重建误差
通道间 firing rate 平衡
输入噪声与 spike sampling noise 的分解
```

建议使用 `T ∈ {1, 2, 4, 8, 16, 32}`。

### 2.4 通过标准

- `E[rate]` 与校准目标的偏差��解释且不随亮度系统性漂移；
- rate 与输入强度保持单调；
- per-channel firing 不出现长期的 G 通道压制/爆炸；
- T 增大时 sampling error 按接近 `1/sqrt(T)` 下降；
- D0 上不强行要求物理优势，D3 上才检验物理假设。

如果 Bernoulli sampling noise 在 D0/D1 上超过量化误差，应把 8-bit 结果定位为可行性实验，而不是性能主证据。

---

## 3. Phase B：容量对齐的最小分类实验

### 3.1 目标

在进入检测前，先判断差距来自编码、SNN、容量还是数据分辨率。

### 3.2 统一设置

- 相同 train/val/test split；
- 相同输入分辨率：先 128，再 256；
- 相同 batch、epoch、optimizer 和随机种子；
- 相同输出通道和下采样倍率；
- 每个配置至少 3 seeds：42/123/456；
- 报告 mean ± std，而非单 seed 最优值。

### 3.3 必做配置

| ID | 编码 | 前端 | 目的 |
|---|---|---|---|
| B1 | Direct | ANN stem | 连续输入上限/基础基线 |
| B2 | μ-law | ANN stem | 非线性连续编码基线 |
| B3 | Bernoulli | ANN stem | 随机编码本身是否有用 |
| B4 | Direct | SNN/LIF | SNN 结构效应 |
| B5 | Bernoulli | SNN/LIF | 完整 Photon-to-Spike |
| B6 | Calibrated Bernoulli | SNN/LIF | metadata 校准版本 |
| B7 | Bernoulli | SNN/LIF + plain conv | 去掉 DoG 先验 |
| B8 | Bernoulli | SNN/LIF + fixed τ/θ | 去掉 adaptive LIF |

### 3.4 通过标准

下一阶段不设“必须超过 Direct”的不现实硬门槛，而设因果门槛：

- B5 不应显著差于 B4；否则 Bernoulli 编码损害了 SNN；
- B6 在 D3 上应优于 B5；否则 metadata 校准没有价值；
- B5/B6 在 D3 上应相对 B1/B2 展现更好的低光鲁棒性，或在相近 mAP 下拥有更高稀疏性；
- B7 和 B8 的退化应能说明 DoG 与 adaptive LIF 是否真正贡献；
- 所有配置必须通过梯度、firing、饱和和 eval state 检查。

---

## 4. Phase C：T-sweep 与时间积分验证

### 4.1 目标

验证“LIF 时间积累是 RAW 统计去噪器”的核心假设。

### 4.2 实验矩阵

在 D2 和 D3 上运行：

```text
T = 1, 4, 8, 16
编码 = Direct / Bernoulli / Calibrated-Bernoulli
前端 = capacity-matched SNN
任务 = 分类 pilot + 检测
```

### 4.3 记录指标

- 分类准确率、mAP@0.5、mAP@[0.5:0.95]；
- 每层 firing rate；
- membrane saturation；
- rate feature SNR；
- 输入到 rate 的重建误差；
- AC ops；
- wall-clock latency；
- 稀疏激活比例；
- 低光/正常光分组结果。

### 4.4 通过标准

不能只要求 mAP ��调增加。应同时观察：

- rate feature SNR 随 T 大体改善；
- 低光子集改善幅度高于正常光；
- T 增加带来的精度收益与 AC/latency 成本可量化；
- 若 T=8/16 无收益，停止继续扩大时间步，转向更高保真编码或空间容量。

---

## 5. Phase D：分辨率、前端容量和检测器对齐

Phase 1 显示，128×128、T=4、浅 calibration 很可能是主要瓶颈。必须把这些因素拆开。

### 5.1 分辨率实验

```text
input_size ∈ {128, 256}
```

优先在 D0/D2 上快速运行，再在 D3 上运行主实验。

### 5.2 前端容量实验

至少比较：

- 当前 0.06M SNN frontend；
- 与 Direct stem 参数量相同的 SNN frontend；
- 增强 calibration：多层 Conv/1×1/通道注意力；
- 增加 SEW channel：`32→64→128` 与 `64→128→256`；
- 相同参数量的 ANN frontend。

### 5.3 检测器对齐

先使用统一轻量检测头完成方法比较，再恢复完整配置：

1. 轻量 FCOS/RetinaNet head：用于快速消融；
2. R50 + LoRA：用于最终性能；
3. Dark-ISP + R50、RAW-Adapter + R50、Direct RAW + R50：作为外部基线。

不能把 frozen R50 + 无 LoRA 的弱 SNN 配置直接与完整 Dark-ISP/Dr. RAW 结果比较。

---

## 6. Phase E：完整真�� RAW 主实验

### 6.1 主数据

优先级：

1. 真实 14-bit CR2/Bayer LOD；
2. PASCALRAW 多光照条件；
3. D2 合成 RAW 作为可控补充；
4. D0 8-bit LOD 只作为兼容/回归测试。

### 6.2 主配置

```text
Input: calibrated 12/14-bit Bayer RAW
Encoder: calibrated Bernoulli / Poisson-inspired spike encoder
T: 4, with T=8 ablation
Frontend: center-surround + adaptive LIF + capacity-matched SEW blocks
Bridge: stronger calibration layer
Detector: R50 with LoRA rank=8 + FPN/RPN/head
Resolution: 256×256 or official training resolution
Seeds: 42/123/456
Epochs: 40–60 with cosine schedule
```

### 6.3 主结果表

必须同时报告：

| 类别 | 指标 |
|---|---|
| 感知性能 | mAP@0.5、mAP@[0.5:0.95]、dark subset mAP |
| 泛化 | PASCALRAW indoor/low-light/outdoor、跨传感器结果 |
| 表示 | feature SNR、firing rate、rate reconstruction error |
| 效率 | 参数量、MAC、AC、稀疏率、显存、wall-clock latency |
| 稳定性 | 3 seeds mean ± std、梯度和膜电位统计 |

### 6.4 主结论门槛

将结果分为三级，不再只设单一 SOTA 门槛：

#### Level 1：可行

- 检测 loss 稳定下降；
- 所有 SNN 层梯度非零；
- firing rate 和 saturation 健康；
- mAP 明显高于随机和退化基线。

#### Level 2：表示增量成立

- capacity-matched Photon-to-Spike 不劣于 Direct SNN；
- D3 真实高位深 RAW 上优于或显著更鲁棒于 Direct/μ-law；
- T-sweep 支持时间积分假设；
- 低光提升不是由更大参数量造成。

#### Level 3：系统增量成立

- 在相近 mAP 下具有更低 AC/MAC 或更高稀疏性；
- 能够给出可复现的 latency/数据移动优势；
- 若无真实芯片，仅称理论硬件映射优势，不称实测能耗优势。

---

## 7. Phase F：能耗和硬件映射分析

### 7.1 当前阶段能做什么

在没有神经形态芯片时，报告：

- 每层 MAC/AC；
- 非零 spike 数；
- 理论 synaptic events；
- activation memory；
- feature transfer bytes；
- GPU/CPU wall-clock latency；
- 45nm 或公开硬件模型下的估计值。

### 7.2 必须避免的表述

不能把：

```text
理论 AC ops × 单次能耗
```

直接写成：

```text
端到端实测 460× 能耗降低
```

在没有硬件部署前，结论只能写为：

> The frontend has lower theoretical event-operation cost and is potentially compatible with neuromorphic hardware.

### 7.3 后续硬件路线

如果软件实验通过，再选择一个硬件目标：

- Loihi/Speck 类事件���动芯片；
- FPGA 稀疏 AC 模拟；
- GPU 上的稀疏 kernel；
- 传感器端或忆阻器阵列原型。

优先选择能够测量真实 spike event 和 memory movement 的平台，而不是只做静态 FLOP 表格。

---

## 8. 实验顺序和资源优先级

### MUST RUN

1. D0–D3 数据审计和 metadata 校准；
2. Phase A 编码统计测试；
3. Phase B capacity-matched 分类实验；
4. Phase C T-sweep：至少 T=1/4/8；
5. D3 真实 RAW 上的 Direct/μ-law/Bernoulli/Calibrated-Bernoulli 对照；
6. 256×256 下的 SNN 与 Direct 对齐实验；
7. 3 seeds 的主要结果。

### SHOULD RUN

8. stronger calibration；
9. DoG/Plain conv 消融；
10. fixed/adaptive LIF 消融；
11. PASCALRAW 跨条件验证；
12. 稀疏率、AC/MAC、latency 和 feature bandwidth 分析。

### NICE TO HAVE

13. T=16/32；
14. SpikFormer 对照；
15. reconstruction decoder 定性分析；
16. 事件相机融合；
17. 真实神经形态硬件部署。

---

## 9. 停止和转向规则

### 继续 Photon-to-Spike 的条件

- D3 上 calibrated Bernoulli 相比 Direct/μ-law 有稳定收益，或在相近精度下显著降低事件计算量；
- T-sweep 支持统计积分假设；
- capacity matching 后差距不再是明显负值；
- 结果在至少两个数据源或两个传感器设置上复现。

### 收缩主张的条件

如果在 D3 上：

- Bernoulli 与 Direct 没有差异；
- T-sweep 没有 SNR/低光收益；
- SNN 仅在降低精度后获得稀疏性；
- 优势只来自更强 calibration；

则将论文收缩为：

> RAW-like signal-to-spike conversion and surrogate-gradient feasibility for hybrid SNN-ANN perception

不再声称物理光子编码带来检测增益。

### 放弃当前编码、保留研究方向的条件

如果 D3 上 Bernoulli 明显劣于 Direct，且增加 T、校准和容量后仍无改善，则保留：

- RAW + SNN 的神经形态前端方向；
- 但更换编码为 calibrated deterministic/Poisson count representation；
- 不把 Bernoulli 抽样本身作为核心贡献。

---

## 10. 每次实验必须保存的产物

每个 run 至少保存：

```text
config.yaml
random_seed
commit_sha
data_manifest.json
sensor_metadata_summary.json
training_log.jsonl
validation_metrics.json
final_metrics.json
firing_stats.json
gradient_stats.json
sparsity_stats.json
op_count.json
qualitative_spike_maps/
```

同时必须记录：

- 输入是否是真实 Bayer；
- bit depth；
- 是否经过 demosaic；
- black/white level 来源；
- exposure/gain 是��可用；
- 是否使用 synthetic RAW；
- 是否使用 LoRA；
- 是否重置 SNN state；
- 评估脚本版本。

---

## 11. 预期最终论文叙事

### 如果结果理想

> We introduce a calibrated photon-statistics-grounded RAW-to-spike frontend that preserves useful sensor-domain information while producing sparse event-like representations for efficient perception. On real high-bit-depth Bayer RAW, the method approaches continuous RAW baselines with substantially lower event-operation cost.

### 如果只有可训练性成立

> We study RAW-to-spike encoding for hybrid neuromorphic perception and establish its surrogate-gradient feasibility, statistical behavior, and current information bottlenecks under limited-bit-depth inputs.

### 当前建议

在完成 D3、capacity matching 和 T-sweep 之前，使用第二种更保守的叙事，不把理论硬件能耗和物理优势写成已经被实验证实的结论。
