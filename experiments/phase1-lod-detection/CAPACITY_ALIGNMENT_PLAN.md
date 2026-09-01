# 容量对齐实验方案（Capacity-Alignment Control Experiments）

**日期**: 2026-08-31 | **状态**: IN PROGRESS（15ep triage 已完成，见 §9 中期结果）
**动机**: Phase 1 verdict 中 P1-I2 差距 −14.7 pts（SNN 5.96 vs Direct 20.74 mAP@0.5）的归因"欠训练"未被排除性证据支持。本方案通过一组低成本对照实验分离三个竞争假设。

## 1. 科学问题

**Q**: SNN 与 Direct 的 14.7 mAP 差距来自哪一层？

| 假设 | 瓶颈位置 | 含义 |
|------|---------|------|
| H1 calibration 容量不足 | rate map → 3ch 的校准层太浅（~1.3K params, DWConv+1×1） | 换强校准层即可追回 |
| H2 SNN 前端层（CS/SEW/LIF）破坏信息 | spike rate map 本身表达力弱 | 需改前端（发放率、T、θ） |
| H3 Bernoulli 编码本身丢信息 | 离散化 + p=x/T ≤ 0.25 的低发放率 | 需改编码（p 映射、确定性 eval） |
| H0 欠训练（作者原归因） | 训练时长不足 | 延长训练即可追回 |

四个假设不互斥，但控制变量可以逐层定位。

## 2. 实验设计（控制阶梯）

所有系统共享：冻结 split、frozen R50 + 同一 FCOSHead、同 optimizer/lr/schedule、128×128、MPS。

### 基准（已完成，不重跑）

- **B-Direct**（R101）: RAW[4ch] → Conv stem(4→32→3) → R50 → head = **20.74**
- **B-SNN**（R100）: SNN前端(64ch rate map) → Calibration(DWConv 64→64 + 1×1→3) → R50 → head = **5.96**

### C1 — SNN + 强校准层（检验 H1）

- 结构：SNNFrontend 不变（输出 64ch rate map）；Calibration 替换为与 Direct stem **完全同构**的 `Conv(64→32,3×3)+BN+GELU+Conv(32→3,3×3)+BN`（参数量 ≈ Direct stem，容量对齐）。
- 对照逻辑：唯一变量 = 输入是 rate map 还是连续 RAW。若 C1 ≈ Direct → H1 成立，瓶颈在校准层；若 C1 仍 ≈ B-SNN → H1 排除，瓶颈在上游。

### C2 — Direct + Bernoulli 编码（检验 H3，"无 SNN 层的 rate map"）

- 结构：RAW → PhotonToSpikeEncoder（同 B-SNN 参数，T=4, p=x/T）→ **时间均值**（得 [B,4,H,W] 模拟 rate map，无 LIF/无卷积）→ Direct stem(4→32→3) → R50 → head。
- 对照逻辑：唯一变量 = 输入是否经过 Bernoulli 离散化。若 C2 ≈ Direct → 编码无损，瓶颈在 SNN 层（H2）；若 C2 塌缩到 B-SNN 水平 → H3 成立，编码本身是瓶颈。
- 附带收益：这是"√T 去噪是否只是把信息平均回来"的最直接测量。

### C3 — 训练预算延长（检验 H0，对全部系统）

- B-SNN / B-Direct / C1 / C2 全部延长至 **30 epochs**（cosine 重调度从 epoch 0 重算），其余不变。
- 对照逻辑：若 B-SNN 在 15→30 epoch 的增益 ≥ C1/C2 的增益且差距收敛 → H0（欠训练）成立；若 SNN 曲线仍显著低于对照 → H0 排除。
- 判读依据：epoch 14 仍陡升（val 0.005→0.078）是 H0 的现有证据，本实验使其可证伪。

### C4（可选，仅当 C1 显著追回时）— 3ch vs 多通道瓶颈

- SNN rate map 64ch 压到 3ch 是结构性信息压缩。变体：校准层输出 3ch 但输入分辨率不变 + 冻结 R50 conv1 权重复制到 64ch 输入（conv1 权重按通道均值初始化），LoRA 式低秩适配。
- 此项改动较大，推迟到 GPU 阶段；本地仅记录为后续 TODO。

## 3. 变量隔离矩阵

| System | Bernoulli 编码 | SNN 层（CS/SEW/LIF） | 校准层容量 | 训练预算 |
|--------|:---:|:---:|:---:|:---:|
| B-Direct | ✗ | ✗ | 强（stem） | 15 / 30 |
| B-SNN | ✓ | ✓ | 弱（DWConv+1×1） | 15 / 30 |
| C1 | ✓ | ✓ | 强（=Direct stem） | 15 / 30 |
| C2 | ✓ | ✗ | 强（=Direct stem） | 15 / 30 |

两两相邻对比正好逐层定位：C2 vs B-Direct → 编码效应；C1 vs C2 → SNN 层效应；B-SNN vs C1 → 校准容量效应。

## 4. 判定标准（Acceptance Criteria）

主指标：test mAP@0.5（VOC all-point，同 frozen evaluate.py）。
每系统跑 **seed 42 单 seed** 做 triage（MPS 成本约束），判定阈值：

| 判据 | 阈值 | 结论 |
|------|------|------|
| A1 | C1 ≥ B-Direct − 3.0 | H1 成立：calibration 是瓶颈，采用强校准层重跑主线 |
| A2 | C1 < B-SNN + 3.0 且 C2 ≥ B-Direct − 3.0 | H2 成立：SNN 层破坏信息，需前端重设计（θ/T/发放率） |
| A3 | C2 < B-SNN + 3.0 | H3 成立：编码是瓶颈，优先改 p 映射与 eval 确定性 |
| A4 | 30ep 下 B-SNN 相对 15ep 增益 > 5 mAP 且差距收敛至 < 5 pts | H0 成立：欠训练是主因 |
| A5 | 以上均不满足 | 多因素叠加 → 升级到 GPU 完整设定（256px/60ep/LoRA），本地不再迭代 |

**理想目标**（非 gate）：定位出单一主导假设且修复路径明确。

## 5. 评测协议修正（伴随本实验强制执行）

1. **eval 确定性**：每个 checkpoint 在 eval 前重置独立 RNG seed，同一 checkpoint 重复推理 K=5 次，报告 mean±std（评审人 #1/#3 共识：个位数 mAP 时采样方差可达报告值的 20–30%）。
2. **训练健康断言**：每 epoch 检查 `l_reg < 0.99`（除 epoch 0）、全层 grad norm > 0、firing ∈ [5%, 80%]，违反即 fail-fast（防 GIoU 死梯度重演 8 epoch）。
3. **参数量审计**：每 run 日志记录校准层与前端可训练参数量，确认 C1 与 B-Direct 的"容量对齐"确实数值成立。

## 6. 实施与成本

| 项 | 内容 | 预估 |
|----|------|------|
| 代码改动 | model.py 新增 `StrongCalibration`、`DirectRateDetector`；train.py `--system` 增加 `snn_strong` / `direct_rate` 选项；eval 增加 K 次重复 | ~100 行，本地 |
| Run 数 | triage: C1/C2 × 15ep（2 run）+ 4 系统 × 30ep（4 run）= 6 run，均 seed 42 | 每 run ≈ R100 同量级（MPS 15ep 已验证可跑） |
| 顺序 | 先 15ep triage（C1/C2）→ 依据 A1–A3 决定 30ep 跑哪几个 | 30ep 跑全 4 系统为默认 |
| 冻结 | evaluate.py 协议不动（仅外围加重复统计）；split 不动（R5） | — |

## 7. 预期产出

- `results/capacity_alignment_*.json` + 汇总表（写回本文件）
- 更新 INSIGHTS：差距归因从"猜测"变为"控制实验证据"
- 为 Phase 1 迭代（INSIGHTS 候选 1/2/3）提供优先级排序依据

## 9. 中期结果（15ep triage，2026-08-31）

| System | test mAP@0.5 (K=5 mean±std) | Run |
|--------|------------------------------|-----|
| B-Direct | 20.74（iter1，单次 eval） | R101 |
| B-SNN | 5.96（iter1，单次 eval） | R100 |
| **C1 (snn_strong)** | **7.78 ± 0.76** | R102 |
| **C2 (direct_rate)** | **7.27 ± 0.56** | R103 |

**判定（15ep triage）**：
- **A3 ✓ → H3 成立（主导）**：C2 vs B-Direct = 7.27 vs 20.74（−13.5 pts）。仅把 Direct 输入换成 Bernoulli 编码后的时间均值（无任何 SNN 层），就复现了几乎全部差距。`p = x/T ≤ 0.25` 的编码本身是主要瓶颈。
- **A1 ✗ → H1 排除（次要）**：C1 vs B-SNN = 7.78 vs 5.96（仅 +1.8 pts）。强校准层只追回少量差距。
- **SNN 层 ≈ 中性**：C1 vs C2 = 7.78 vs 7.27（+0.5 pts）。CS/SEW/LIF 层在当前设定下既不显著破坏也不显著增益信息。

**含义**：14.7 pts 差距的分解 ≈ 13.5（编码） + 1.8（校准容量） + 0.5（SNN 层，含噪声）。迭代优先级应从"延长训练"（H0）转向**编码方案重设计**（p 映射方式、发放概率上限、eval 确定性）。

**执行偏差记录**：
- 15ep triage 的 C1/C2 由本次会话执行；B-SNN/B-Direct 引用 iter1 结果（单次 eval，无 std）——跨 run 的 eval 协议存在轻微不对齐（K=1 vs K=5），但差距量级（13+ pts）远超该噪声。
- 30ep 复核：SNN 侧由遗留的 iter2 进程承担（40ep，同 config，results_iter2/）；Direct/snn_strong/direct_rate 30ep 用隔离目录（checkpoints_capalign30/）执行，避免 checkpoint 同名覆写。
- **事故记录**：iter2 进程（前一会话启动）将 checkpoint 写入共享 `checkpoints/`，已覆写 iter1 的 `best_snn_seed42.pt`（epoch 14, val 0.078 → epoch 22+, val 0.0897）。iter1 的 results JSON 与 verdict 未受影响。train.py 已加 `--ckpt-dir` 参数防再发。

## 10. 40ep 复核结果（2026-08-31，最终）

预算对齐说明：SNN/Direct 40ep 由 iter2 链（results_iter2/）提供；C1/C2 以相同 40ep 预算复跑（results_capalign/，checkpoints_capalign/）。

| System | 15ep | 40ep (test mAP@0.5) | 40ep vs Direct |
|--------|------|---------------------|----------------|
| B-Direct | 20.74 | **25.01 ± 0.00** | — |
| B-SNN | 5.96 | 10.11 | −14.9 |
| C1 (snn_strong) | 7.78 ± 0.76 | **10.42 ± 0.48** | −14.6 |
| C2 (direct_rate) | 7.27 ± 0.56 | **10.27 ± 0.46** | −14.7 |

### 判定矩阵（最终）

| 判据 | 阈值 | 实际 | 结论 |
|------|------|------|------|
| A1（H1 校准容量） | C1 ≥ 22.0 | 10.42 | ✗ **排除**（40ep 下仅 +0.3 vs B-SNN） |
| A2（H2 SNN 层） | C1 < 13.1 且 C2 ≥ 22.0 | ✓ / ✗ | ✗ **排除**（C1 ≈ C2，SNN 层中性 ±0.2） |
| A3（H3 编码） | C2 < 13.1 | 10.27 | ✓ **成立（主导，决定性）** |
| A4（H0 欠训练） | SNN 增益 > 5 且差距 < 5 | +4.15 / −14.9 | ✗ **排除**（两系统等比增益，差距恒定） |

**结论：14.9 pts 差距中 ~14.7 pts 由 PhotonToSpikeEncoder 的 Bernoulli 编码贡献**；校准容量、SNN 层（CS/SEW/LIF）、训练预算合计贡献 < 1 pt。三个含编码的系统在足额预算下全部收敛到 10±0.2，连续输入系统收敛到 25——分离异常干净。

### 机理诊断（新洞察，超出原方案预期）

`p = x/T` + T 步 Bernoulli + 时间均值，在数学上等价于一个 **T+1 电平量化器**：rate = k/T, k~Binomial(T, p)，取值仅 ∈ {0, 1/T, …, 1}，与 x 的连续值无关。T=4 时每像素信息上限 log₂(5) ≈ 2.3 bits，而输入是 8-bit（256 电平）。**瓶颈是量化，不只是采样噪声**——这同时解释了：
- 为何 √T 去噪主张在此实现下无效（编码本身先丢了 ~5.8 bits）
- 为何 INSIGHTS_iter2 归因的 "T=4 信息瓶颈" 成立，但其候选归因 "SEW 容量" 被本实验否定（C1 强校准 + C2 无 SEW 均同样塌缩到 ~10）
- 为何 SynRAW 上 SNN 曾大幅领先 μ-law：合成 12-bit 场景下 5 电平损失相对更小（待验证）

### 对迭代队列的修订（替代 INSIGHTS_iter2 的 next actions）

1. **编码重设计优先于 256px**：候选按预期收益排序——(a) T=16（17 电平，~4.1 bits）；(b) p = x（不除以 T，需处理 bright 端饱和：限制 x 归一化上限或用 per-step p = min(x,1)）；(c) 分组时间步（每步编码不同 bit 平面）。
2. 256px / SEW 容量增强降级为编码修复之后的次级项。
3. eval 确定性化已落地（K=5 mean±std，本方案 §5.1）。

## 11. T-sweep：T=16 编码对照（2026-09-01 启动）

**动机**（§10 修订队列候选 (a)）：§10 已定位瓶颈为编码的 **T+1 电平量化**（T=4 → 5 电平 ≈ 2.3 bits）。T=16 将电平数提升到 17（≈4.1 bits），是检验"量化瓶颈"假说的最便宜路径——仅改 config，无代码改动。

### 设计

沿用 §2 控制阶梯，T 从 4 → 16（`configs/config_T16.yaml`），其余全部不变（128px / seed 42 / 40ep / K=5 eval），输出隔离到 `results_T16/` + `checkpoints_T16/`：

| System | T | 检验内容 |
|--------|---|---------|
| C2-T16 (direct_rate) | 16 | **决定性**：纯量化效应（无 SNN 层混淆），rate ∈ {0, 1/16, …, 1} |
| C1-T16 (snn_strong) | 16 | SNN 层在高 T 下是否仍中性（注意混淆，见下） |

### 判据

| 判据 | 阈值 | 结论 |
|------|------|------|
| A-T1 | C2-T16 ≥ C2-T4 + 5 mAP（≥15.3） | 量化瓶颈**确认**：编码重设计沿 T 轴有效，T-sweep 继续推（T=32/64）或直接改 p=x |
| A-T2 | C2-T16 < C2-T4 + 3 | 量化瓶颈**部分否定**：瓶颈不止电平数（如 eval 采样方差 / p≤x/T 的低信息密度），转向 p=x 与确定性 eval |
| A-T3 | C1-T16 vs C2-T16 差距 > 3 mAP | 高 T 下 SNN 层不再中性（LIF 时序动态与 T 交互）——前端设计需随 T 重调 |

### 已知混淆（预注册）

- **C1-T16 不是纯量化对照**：p=x/16 使每步 LIF 输入电流缩小 4×（总量不变），LIF 的 θ/τ 与逐步发放动态随 T 变化——C1-T16 与 C1-T4 的差异混合了"电平数"与"LIF 动态"两个变量。**因此 C2-T16 才是量化假说的判定 run，C1-T16 仅作 SNN 层交互的观察项。**
- C2 的 STE 梯度路径：训练时梯度经 p=x/T 流向输入归一化（无参），对 C2 无实际学习路径差异（stem 可训练部分不受 T 影响）——与 §2 一致。

### 预算

C2-T16 ≈ 12 min（MPS，encoder 16 步 Bernoulli 但无逐步卷积）；C1-T16 预计数小时（16 步逐步过 CS/SEW）。

## 8. 风险

- 15ep triage 下 C1/C2 都未收敛 → 判定仅看相对差距方向，绝对值作参考（30ep 复核）
- MPS 速度限制 30ep × 4 系统的墙钟时间 → 若单 run > 8h，砍到 30ep 只跑 B-SNN/C1/C2 三系统（B-Direct 30ep 可后补）
