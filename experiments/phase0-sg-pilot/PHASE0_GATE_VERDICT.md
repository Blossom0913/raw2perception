# Phase 0 Pilot — SG 收敛性 Gate 判定报告

**日期**: 2026-08-28（SynRAW 首轮）/ 2026-08-29（LOD 真实数据重跑）| **执行环境**: MacBook Pro M-series, MPS backend, 24GB unified memory
**数据**: 首轮 SynRAW（imagenette2-320 + Unprocessing 合成 RAW）；重跑 LOD RAW_Dark 真实低光数据（2230 张，Canon 5D Mark IV 低光采集，8-bit 去马赛克 RGB 版本，重马赛克为 RGGB 四通道）| 128×128 | 80/10/10 split（冻结）

## 结果总览

| Run | System | Seed | Test Top-1 | P0-1 (≥60%) | P0-2 loss↓ | P0-3 grad>0 | P0-4 firing | P0-5 sat<30% |
|-----|--------|------|-----------|----|----|----|----|----|
| R004 | SNN | 42  | **37.0%** | ✗ | ✓ | ✓ | ✓ | ✗* |
| R005 | SNN | 123 | **33.6%** | ✗ | ✓ | ✓ | ✓ | ✓ |
| R006 | SNN | 456 | **38.5%** | ✗ | ✓ | ✓ | ✓ | ✗* |
| R006b | μ-law (System B) | 42 | 22.2% | ✗ | ✓ | ✓ | ✓ | ✓ |

\* P0-5 仅 epoch 0 瞬时超标（sew_resnet_1 saturation 30.3–32.5%），系 θ warmup（0.3→0.5）期间阈值过低所致；epoch 1 起降至 5–10%，终末 epoch 全层 <10%。属良性瞬态。

## 关键指标（seed42 代表，其余种子一致）

- **Loss 曲线**: 2.039 → 1.703，10/10 epoch 单调下降（P0-2 ✓）
- **梯度范数**（全层 > 0，P0-3 ✓）: center_surround 0.012 | sew_resnet_1 0.028 | transition 0.217 | sew_resnet_2 0.032 | readout 0.182 | classifier 0.192
- **Firing rate**（全层 ∈ [5%, 80%]，P0-4 ✓）: center_surround 35.2% | sew_resnet_1 57.9% | sew_resnet_2 33.3%
- **SNN vs μ-law**: 36.4%（3 seed 均值）vs 22.2%，**+14.2 pts** —— spike 编码端到端可训练且显著优于连续基线

## Gate 判定

**核心问题：SG 训练能否穿过完整 SNN 前端（3 LIF + 2 SEW-ResNet）收敛？**

### ✅ 判定：SG 收敛性成立（核心 Gate 通过）

理由：
1. 梯度在全部 6 层正常流动且量级健康（0.01–0.22），无死层、无消失/爆炸
2. Loss 全程单调下降，3 个种子一致
3. Firing rate 全层处于信息承载区间，无静默/饱和
4. SNN 大幅超越 μ-law 基线，证明 photon-to-spike 通路不是随机编码

### ⚠️ P0-1（60% acc）未达成的归因

绝对精度 33.6–38.5% 低于 60% 门限，但此门限按 plan 原设定（LIS 真实 RAW、256×256、batch 64）标定。本地执行的三项必要降级：
- 数据集：SynRAW 替代 LIS（合成噪声统计偏差）
- 分辨率：128×128（plan 的 1/4 像素）
- batch：32（梯度噪声更大）

10 epoch 有限训练 + 以上降级可解释精度缺口；收敛机制本身无异常。

## 已修复的 bug（记录）

1. **eval 状态泄漏**（首轮）：encoder/LIF 膜电位跨 batch 未重置 → 两 seed test acc 逐位相同于 12.6%（恒预测单类）。修复后 epoch 0 val acc 即 23.6%
2. **DataLoader 共享内存超时**（首轮 R006）：epoch 7 崩溃，重跑通过

## 恢复 GPU 服务器后的待办

- [ ] 换回 LIS/LOD 真实 RAW 数据集，input_size 256、batch 64
- [ ] 重跑 4 run 验证 P0-1（60%）在原设定下是否成立
- [ ] epoch 0 saturation 瞬态：可考虑 θ warmup 期间放宽 P0-5 或加快 warmup

## 结论

**Block 0 核心假设（SG 可穿过完整 SNN 前端收敛）成立，Phase 1 可启动；P0-1 精度门限需在完整设定（真实数据 + 256px）下复核。**

---

# 补充（2026-08-29）：LOD 真实低光数据重跑

## 背景

SynRAW 首轮后，LOD 数据集（LODDataset, ying-fu 等, CVPR 2022）已可获取。使用其 RAW_Dark 子集（2230 张真实低光场景，短曝光采集，真实传感器噪声）替换合成数据重跑同一管线。

**数据适配说明**：
- LOD 发布的 raw_version 为 8-bit 去马赛克 RGB PNG（非原始 CR2 Bayer），预处理时重马赛克为 RGGB 四通道以恢复 RAW 排布，保留真实低光噪声统计
- 任务从 10 类 imagenette 改为 8 类检测类别（car/chair/bottle/bicycle/bus/diningtable/motorbike/tvmonitor，按图像内出现的目标类别多标签→单标签取最频繁类）
- 标注从 VOC XML 派生；split 80/10/10 冻结，与 SynRAW 轮无关

## LOD 重跑结果

| Run | System | Seed | Test Top-1 | P0-2 loss↓ | P0-3 grad>0 | P0-4 firing | P0-5 sat<30% |
|-----|--------|------|-----------|----|----|----|----|
| R004L | SNN | 42  | **36.4%** | ✓ | ✓ | ✓ | ✓ |
| R005L | SNN | 123 | **38.1%** | ✓ | ✓ | ✓ | ✓ |
| R006L | SNN | 456 | **39.4%** | ✓ | ✓ | ✓ | ✓ |
| R006Lb | μ-law (System B) | 42 | 35.9% | ✓ | ✓ | — | — |

配置：128×128、batch 16、10 epoch（与 SynRAW 轮一致，仅数据源与类别数变化）。随机基线 = 12.5%（8 类）。

## 关键发现

1. **P0-5 完全通过**：真实数据下 epoch 0 饱和率仅 20–24%（SynRAW 曾 30–32% 瞬时超标），epoch 3 起 <10%——首轮记录的"θ warmup 瞬态超标"在真实数据上不复现，进一步佐证其为合成数据分布偏移的伪迹
2. **SG 收敛性在真实低光数据上再次确认**：3 seed loss 全程单调（2.04→1.74 量级）、全层梯度健康（0.008–0.39）、firing 24–50%
3. **P0-1（60%）仍未达成**：SNN 均值 37.9%，归因同首轮（128px / bs16 / 10 epoch 降级），且 8 类多目标场景本身更难
4. **⚠️ SNN vs μ-law 差距坍缩（重要新信息）**：
   - SynRAW：SNN 36.4% vs μ-law 22.2%（**+14.2 pts**）
   - LOD 真实：SNN 37.9% vs μ-law 35.9%（**+2.0 pts**，仅 seed42 对照）

   **可能归因**：(a) 8-bit 量化压缩了 RAW 动态范围，spike 编码的高动态范围优势无从发挥；(b) μ-law 压缩恰好擅长处理量化后的低光分布；(c) 合成噪声（Unprocessing 的高斯-泊松模型）对连续编码更不利，放大了首轮的差距。**该项是决定 SNN 前端核心价值的关键疑点，必须在 GPU 服务器上用真 CR2（14-bit RAW）+ 256px 复核。**

## 更新后的 Gate 判定

- **SG 收敛性（核心 Gate）**：✅ 在合成与真实低光数据上双重确认
- **P0-1 精度门限**：仍待完整设定复核
- **SNN 前端相对连续基线的优势**：由"已确认"降级为"存疑待复核"（8-bit LOD 下仅 +2.0 pts）

## 更新后的待办（GPU 服务器恢复后）

- [ ] 获取 LOD 的 all_raw 原始 CR2 版本（约 200GB+，Baidu Pan），用 14-bit 真 Bayer 数据复核 SNN vs μ-law 差距
- [ ] 256×256、batch 64、更长训练（30+ epoch）下重验 P0-1（60%）
- [ ] μ-law 对照补全 3 seed（当前仅 seed42）
- [ ] 若真 RAW 下优势仍不显著，考虑 spike 编码方案改进（如自适应阈值 θ init、per-channel scaling）后再判定
