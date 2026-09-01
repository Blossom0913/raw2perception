# Phase 1 Gate Verdict — LOD Detection Pilot (Local MPS Degraded Run)

**Date**: 2026-08-31
**Run**: iter1 (15 ep) + iter2 延长复核 (40 ep), seed 42, MPS (MacBook), 128×128, batch 8
**Plan**: refine-logs/EXPERIMENT_PLAN.md Block 1 (LOD 检测主结果)
**Acceptance**: ACCEPTANCE_CRITERIA.md (degraded pilot conditions)
**iter2 更新**（详见 INSIGHTS_FROM_RUN_iter2.md）: 40 ep 延长训练将 SNN test mAP 提至 **10.1%**（iter1: 5.96%），Direct 提至 25.0%，验收仍 6/6 PASS；两曲线 ~ep30 平台，SNN/Direct 比值稳定在 ~0.40 → 差距归因从前端「欠训练」修正为 **T=4/128px/SEW 容量的信息瓶颈**，GPU full run 优先级：256px > T=8 > 容量增强。

**容量对齐实验更新**（2026-08-31，详见 CAPACITY_ALIGNMENT_PLAN.md §9–10）: C1（SNN+强校准 10.4%）/ C2（Direct+Bernoulli 编码 10.3%）对照将 −14.9 pts 差距**定位到 PhotonToSpikeEncoder 本身**（`p=x/T` + 时间均值 = 5 电平量化器，每像素 ~2.3 bits），SEW 容量与校准容量被排除（各 <1 pt 贡献）。迭代优先级修订为：**编码重设计（T=16 / p=x）> 256px > 容量增强**。

## Verdict: ✅ PASS（最低条件 6/6）— 核心科学问题已回答，理想目标未达（FIXABLE，迭代空间明确）

### 核心问题

> focal + GIoU 检测损失能否通过 SNN 前端的代理梯度（SG）收敛，并产生非平凡 mAP？

**答案：能。** 检测损失穿过整个 SNN 前端（encoder → CS → SEW1 → SEW2）端到端 SG 训练收敛，Phase B det loss 9/9 epoch 单调下降，test mAP@0.5 = 5.96%（> 5.0 最低线）。这是本项目第一次在真实低光数据（LOD RAW_Dark）上验证检测级 SG 收敛。

## Results

| System | test mAP@0.5 | 说明 |
|--------|-------------|------|
| A: SNN frontend + calibration + frozen R50 + FCOS head | **0.0596 (5.96%)** | 15 epochs，曲线末段仍在陡升（val 0.005→0.078） |
| B: Direct control（2层 conv stem + frozen R50 + 同头） | **0.2074 (20.7%)** | 同 budget 下限基线 |

### Acceptance 判定（最低条件）

| 条件 | 阈值 | 实际 | 状态 |
|------|------|------|------|
| P1-1 det loss 单调（Phase B） | ≥70% epoch-pairs 下降 | 9/9 = 100% | ✅ |
| P1-2 SNN 梯度流 | 所有层 grad norm > 0 | 0.03–0.55（全正） | ✅ |
| P1-3 firing 界 | ∈ [5%, 80%] | CS 0.32 / SEW1 0.55 / SEW2 0.27 | ✅ |
| P1-4 饱和率 | <30% from epoch 1 | ~11.5% | ✅ |
| P1-5 test mAP@0.5 | ≥ 5.0 | 5.96 | ✅ |
| P1-C1 Direct 对照可训练 | 单调 + mAP≥5 | 100% 单调，20.7 | ✅ |

**Overall: PASS (6/6)**。结果 JSON：`results/phase1_pilot_snn_seed42_results.json`、`results/phase1_pilot_direct_seed42_results.json`。

### 理想目标差距

| 目标 | 阈值 | 实际 | 差距 | 归因 |
|------|------|------|------|------|
| P1-I1 | SNN mAP ≥ 15 | 5.96 | −9.0 pts | 欠训练（epoch 14 仍在陡升，无平台）；calibration 容量不足 |
| P1-I2 | SNN ≥ Direct − 2 | 5.96 vs 20.7 | −14.7 pts | Direct 意外强（frozen R50 对 RGB-like 输入鲁棒）；SNN 欠训练 + 8-bit 动态范围压缩削弱 spike 编码优势 |

## 关键观察

1. **SNN 检测 SG 收敛成立**：这是 Phase 1 的 gate 问题，已确认。损失、梯度、firing、饱和全部健康。
2. **SNN 5.96 mAP 是下界而非上限**：训练曲线无饱和迹象，延长训练是第一优先迭代（INSIGHTS 候选 1）。
3. **Direct 对照 20.7 mAP 抬高证明门槛**：frozen ImageNet R50 + 简单校准即达 20.7；SNN 前端要有增量价值必须显著缩小 −14.7 pts 差距。
4. **8-bit 数据局限（承 Phase 0）**：LOD 重马赛克数据动态范围被压缩，spike 编码的 √T 去噪优势被削弱——真 14-bit CR2 复核仍是 GPU 服务器上的首要待办。

## 训练中修复的 bug（详见 code_analysis.md 修改历史）

- C-1: focal loss 背景样本被 valid 过滤排除（label=-1）→ bg=num_classes，全位置参与
- C-2: fcos_assign 面积排序方向反 → descending，最小框最后写入
- C-3: FrozenR50 内 no_grad 切断梯度 → requires_grad_(False) + train() override
- L1-诊断: reg 头线性输出负 ltrb → 反转框 → clamp 杀梯度（reg 恒 1.0000 达 8 epoch）→ softplus + bias init
- 验收阈值单位：fraction vs percent 两个分支都修正（P1-5 / P1-C1）

方法论教训已写入 `INSIGHTS_FROM_RUN_iter1.md`（含 dead-ends 与 KB 回写 pattern）。

## Gate 决策

**FIXABLE → 继续 Phase 1 迭代（本地低成本优先）**，依据 INSIGHTS_FROM_RUN_iter1.md 的候选队列：

1. 【PARAM】训练延长至 30–40 epoch + cosine 重调度（SNN 未饱和，最便宜）
2. 【CODE】calibration 容量增强（多层 conv / 通道注意力），对齐 Direct stem 有效容量
3. 【PARAM】T=8 复跑（√T 去噪假设首次检验）
4. 【CODE】per-channel input scaling（Bayer 通道不平衡）

无 ABANDON 理由：最低条件全过 + 4 个明确 idea 候选 + 修复路径清晰（欠训练是主因）。

## 下一阶段 TODO（GPU 服务器 full run，承 Phase 0 verdict 清单）

- [ ] 14-bit 真 CR2 数据复核（动态范围 → spike 编码优势是否恢复）
- [ ] 256×256 分辨率 + 60 epoch 完整 schedule + 3 seeds (42/123/456)
- [ ] LoRA 微调 frozen R50（P1-I2 差距的假设检验）
- [ ] PASCALRAW 迁移验证
- [ ] T-sweep (T=4/8/16) 系统化（√T 去噪）

## Red Line 合规

R1 eval 冻结（单位修复发生在审核期内，且属 metric bug 修复并记录）✓ | R3 无硬编码输出 ✓ | R5 split 沿用 Phase 0 冻结划分 ✓ | 其余无触犯。
