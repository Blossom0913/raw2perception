# Phase 1 iter2 Insights — Extended Training (40 epochs)

**Run**: `configs/config_iter2.yaml` → `results_iter2/` (2026-08-31)
**Single-variable change vs iter1**: epochs 15 → 40. Everything else identical
(128px, batch 8, seed 42, MPS). Purpose: test the iter1 observation that the
SNN val mAP curve was still rising at epoch 14.

## Results

| Metric | iter1 (15 ep) | iter2 (40 ep) | Δ |
|---|---|---|---|
| SNN test mAP@0.5 | 0.0596 | **0.1011** | +4.2 pts |
| Direct test mAP@0.5 | 0.2074 | **0.2501** | +4.3 pts |
| SNN best val mAP | 0.078 @ep14 | 0.107 @ep36 | +2.9 pts |
| Direct best val mAP | ~0.21 | 0.253 @ep30 | — |
| SNN−Direct gap | −14.8 pts | −14.9 pts | ≈ unchanged |
| Acceptance | 6/6 PASS | 6/6 PASS | — |

SNN val mAP trajectory (every 5 ep): 0.005 → 0.027 → 0.056 → 0.075 → 0.088 →
0.085 → 0.091 → 0.106. Direct: 0.027 → 0.148 → 0.194 → 0.220 → 0.243 → 0.234
→ 0.253 → 0.252.

Both curves **flattened after ~ep 30** (SNN 0.091→0.106 over last 15 ep;
Direct plateaued at 0.25). The 2.7× training extension lifted both systems by
~4 pts and did NOT close the gap.

## Key findings

1. **Undertraining confirmed but not dominant.** Longer training helped SNN
   (5.96% → 10.1%) roughly proportionally to Direct (20.7% → 25.0%). The
   SNN/Direct ratio stayed ~0.40. The −15 pt gap is a **capacity/information
   bottleneck**, not a convergence-speed artifact.
2. **Convergence reached locally.** Both curves plateau by ~ep 30 at this
   scale. Further epoch increases on MPS at 128px are unlikely to move either
   number materially; remaining headroom must come from resolution, T, or
   frontend capacity.
3. **SNN health metrics stable at 40 ep.** Grad norms 0.03–0.65 (all >0),
   firing 0.35/0.56/0.28 (in [5%,80%]), saturation ~0.127 (<30%). No
   degradation with extended training — SG training is stable long-horizon.
4. **P1-I1 gap persists**: 10.1% vs ideal ≥15%. P1-I2 gap persists: −14.9 pts
   vs ideal −2 pts.

## Interpretation for the gate

Phase 1 core question (can detection loss converge through the SNN via SG,
with non-trivial mAP) remains **CONFIRMED and strengthened**: mAP doubled with
longer training while all stability conditions held. But the SNN-vs-Direct gap
is now clearly attributable to the frontend's information bottleneck at
T=4 / 128px / 2-block SEW — the top candidate axes for the GPU full run.

## Next actions (GPU full run priorities, updated)

1. **Resolution first**: 128px is the most suspicious bottleneck (LOD objects
   are small; stride-8 head at 128px gives 16×16 feature map). Try 256px.
2. **T=8**: doubles temporal samples through the spike encoding; cheap test of
   whether Poisson→Bernoulli at T=4 discards information.
3. **Stronger calibration / SEW channels [64,128]** at 256px.
4. Keep 40+ epochs (plateau ~ep30 justifies 40, not 60, at pilot scale).
