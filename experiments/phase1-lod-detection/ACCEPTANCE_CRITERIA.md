# Acceptance Criteria — Phase 1 Pilot (Detection SG Convergence Gate)

**Block**: Block 1 / Milestone M2-M3（降级本地版）
**Runs**: R100 (SNN, seed 42) + R100b (Direct-RAW 对照, seed 42)；时间允许补 seed 123/456
**Date**: 2026-08-31
**Source**: `refine-logs/EXPERIMENT_PLAN.md` Block 1 + Phase 0 gate verdict 建议

---

## 降级声明（与原 Plan Block 1 的差异，全部记录）

| 项 | 原计划 | 本 pilot | 理由 |
|----|--------|----------|------|
| 硬件 | 2× RTX 4090, ~50 GPU-h/run | MacBook MPS 24GB | 无远程 GPU 服务器 |
| 数据 | LOD 原始 CR2 14-bit | LOD RAW_Dark 8-bit 重马赛克 RGGB（同 Phase 0） | all_raw ~200GB 不可得 |
| 分辨率 | 未降级 | 128×128（整图 resize） | MPS 内存/速度 |
| 检测器 | R50 frozen + LoRA + 完整检测头 | R50(ImageNet) frozen 至 layer2（无 LoRA）+ 单级 FCOS 头 | pilot gate 只验证核心假设；LoRA 延迟到 GPU 版 |
| Epoch | 60（两阶段 10+50） | 15（两阶段 5+10） | 本地时长 |
| batch | 64 | 8 | MPS 内存 |
| Seeds | 3 | 1（seed 42），时间允许再补 | 本地时长 |
| Baseline 系统 | 5 系统 | 2 系统（SNN 主方法 + Direct-RAW 下界对照） | gate 只需最小对照 |

**Gate 核心问题**：focal+GIoU 检测损失能否穿过完整 SNN 前端（3 LIF + 2 SEW-ResNet）经 SG 训练收敛，并产出非平凡的 mAP？

---

## Minimum Pass Conditions (ALL must be met)

| ID | Condition | Metric | Threshold |
|----|-----------|--------|-----------|
| P1-1 | 检测损失收敛 | L_det（focal+GIoU，Phase B 段）epoch 曲线 | ≥70% 相邻 epoch 对单调下降（允许噪声） |
| P1-2 | 梯度流 | 全部 SNN 层梯度 L2 范数 | > 0（无死层） |
| P1-3 | Firing rate | 每 SNN 层 firing rate | ∈ [5%, 80%] |
| P1-4 | 膜电位饱和 | V>2θ 比例（warmup 后，epoch≥1） | < 30% |
| P1-5 | 非平凡检测 | test mAP@0.5（best-val 模型） | ≥ 5.0 |
| P1-C1 | 对照系统可训练 | Direct-RAW 对照的 L_det 也下降且 mAP@0.5 ≥ 5 | 验证头/backbone 通路本身无 bug |

## Ideal Targets

| ID | Target | Goal |
|----|--------|------|
| P1-I1 | mAP@0.5 | ≥ 15.0（128px 降级下有意义的检测水平） |
| P1-I2 | SNN ≥ Direct | SNN mAP 不低于对照 −2 mAP |
| P1-I3 | 梯度健康 | SNN 层梯度范数量级 1e-3 – 1e0，无消失/爆炸趋势 |
| P1-I4 | 参数可学习 | τ/θ 相对 init 有漂移 |

## Failure Conditions

| ID | Condition | Consequence |
|----|-----------|-------------|
| P1-F1 | L_det 不降但对照降 | SNN 专属问题：surrogate 换 Sigmoid / T=8 / 减 SEW block |
| P1-F2 | 两者都不降 | 头/backbone 问题：查 assignment、lr、focal α/γ |
| P1-F3 | mAP ≈ 0 但 loss 降 | decode/NMS/评估 bug 优先排查 |
| P1-F4 | firing 出界 | θ warmup 调整（同 Phase 0 决策树） |

## Evaluation Protocol

1. 数据：LOD RAW_Dark 2230 张，**冻结沿用 Phase 0 的 80/10/10 split**（按 phase0 data/LOD 目录成员关系，不重新切分 — R5）
2. 输入：整图 resize 128×128（packed RGGB 4ch），框按比例缩放；训练集 photometric 增广（gain [0.5,2.0]、黑电平抖动）+ 水平翻转（同步翻框）
3. 训练：15 epoch，两阶段损失调度 — Phase A (epoch 0-4): 0.3·L_det + 0.7·L_recon；Phase B (epoch 5-14): 1.0·L_det + 0.1·L_recon
4. 每 epoch 记录：L_det / L_recon / val mAP@0.5 / 每层梯度范数 / firing rate / 饱和率 / τ,θ
5. 最终：best-val 模型跑 test，mAP@0.5（VOC all-point AP，IoU 0.5，difficult 忽略）+ 逐类 AP
6. 结果输出 `results/phase1_pilot_{system}_seed{N}_results.json`（标准 JSON，含 acceptance 判定）

## Red Lines（继承）

- R1/R2: `eval/evaluate.py` 审核后冻结
- R3: 预测必须来自真实前向
- R5: split 沿用 Phase 0 冻结划分，不重切
- R6: 数据 prepare 后固定，增广仅在线
