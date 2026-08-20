# Acceptance Criteria — Phase 0 Pilot (SG Convergence Gate)

**Block**: Block 0 / Milestone M1
**Runs**: R004-R006 (3 seeds) + R006b (control)
**Date**: 2026-08-17
**Source**: `refine-logs/EXPERIMENT_PLAN.md` Block 0

---

## Minimum Pass Conditions (ALL must be met)

| ID | Condition | Metric | Threshold | Source |
|----|-----------|--------|-----------|--------|
| P0-1 | SNN top-1 accuracy | Top-1 acc (System A, mean of 3 seeds) | ≥ 60% | Block 0 success criterion |
| P0-2 | Loss convergence | Training loss curve | Monotonically decreasing (allowing noise) | Block 0 success criterion |
| P0-3 | Gradient flow | Gradient norm per layer (center-surround, SEW-ResNet-1, SEW-ResNet-2, LIF params) | > 0 for all layers | Block 0 success criterion |
| P0-4 | Firing rate bounds | Per-layer firing rate | ∈ [5%, 80%] for all layers | Block 0 success criterion |
| P0-5 | Membrane saturation | V_mem saturation rate (V > 2θ) | < 30% | Block 0 monitoring checklist |

## Ideal Targets

| ID | Target | Metric | Goal |
|----|--------|--------|------|
| P0-I1 | SNN top-1 accuracy | Top-1 acc | ≥ 70% (approaching μ-law control) |
| P0-I2 | Seed variance | std of 3 seeds | ≤ 3% |
| P0-I3 | Firing rate stability | Per-layer firing rate across epochs | No sudden collapse or explosion |
| P0-I4 | τ/θ learning | Learnable parameter drift | τ and θ change from init values |

## Control Comparison

| ID | Condition | Metric | Threshold |
|----|-----------|--------|-----------|
| P0-C1 | Control (μ-law) accuracy | Top-1 acc (System B) | ≥ SNN accuracy (upper bound on linear separability) |
| P0-C2 | Gap | System B - System A | < 30% (if gap > 30%, SNN features are too degraded) |

## Failure Conditions (triggers decision tree)

| ID | Condition | Consequence |
|----|-----------|-------------|
| P0-F1 | Top-1 acc < 60% BUT loss decreasing | lr sweep + surrogate switch + θ warmup adjustment |
| P0-F2 | Loss plateau (not decreasing) | T=8, reduce to 1 SEW-ResNet block, add skip connections |
| P0-F3 | Gradient vanishes in deep layers | Gradient scaling, reduce α in ATan |
| P0-F4 | Still failing after 2 adjustments | FALLBACK: ANN-to-SNN conversion |
| P0-F5 | Firing rate < 5% (dead spikes) | θ warmup + T increase |
| P0-F6 | Firing rate > 80% (saturation) | Increase θ or decrease τ |

## Evaluation Protocol

1. **3 seeds**: seeds = [42, 123, 456], report mean ± std
2. **Epochs**: 10 epochs, batch size 64
3. **Data**: LOD dataset, 8-class classification, 80/10/10 train/val/test split
4. **Metrics computed per epoch**:
   - Training loss (per batch, averaged per epoch)
   - Validation Top-1 accuracy
   - Gradient norm per layer (L2 norm)
   - Firing rate per layer (mean spike count / T)
   - Membrane potential saturation rate (% neurons with V > 2θ)
   - Learnable parameter values (τ, θ)
5. **Final evaluation**: test set Top-1 accuracy (best epoch model)

## Output Format

Results JSON saved to `results/phase0_pilot_seed{N}_results.json`:
```json
{
  "stage": "phase0_pilot",
  "seed": 42,
  "system": "snn",
  "timestamp": "2026-08-18T...",
  "metrics": {
    "top1_acc": {"value": 0.65, "ci_lower": 0.62, "ci_upper": 0.68},
    "loss_curve": {"first": 2.1, "last": 0.8, "monotonic": true},
    "grad_norm": {"center_surround": 0.5, "sew_resnet_1": 0.3, "sew_resnet_2": 0.2, "lif_params": 0.1},
    "firing_rate": {"center_surround": 0.45, "sew_resnet_1": 0.30, "sew_resnet_2": 0.20},
    "saturation_rate": {"center_surround": 0.10, "sew_resnet_1": 0.15, "sew_resnet_2": 0.12},
    "learnable_params": {"tau": [0.22, 0.20, 0.18], "theta": [0.48, 0.50, 0.52]}
  },
  "acceptance": {
    "P0-1": {"condition": "top1_acc >= 0.60", "value": 0.65, "pass": true},
    "P0-2": {"condition": "loss_monotonic_decrease", "value": true, "pass": true},
    "P0-3": {"condition": "all_grad_norms > 0", "value": true, "pass": true},
    "P0-4": {"condition": "all_firing_rates in [0.05, 0.80]", "value": true, "pass": true},
    "P0-5": {"condition": "saturation_rate < 0.30", "value": true, "pass": true},
    "overall": "PASS"
  }
}
```
