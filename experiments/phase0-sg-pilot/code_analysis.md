# Code Analysis: phase0-sg-pilot

## Pipeline Workflow
```
data/prepare.py → LOD RAW images + Bayer packing + metadata
    ↓
src/dataset.py → PyTorch DataLoader with augmentation
    ↓
src/model.py → SNN frontend (Photon-to-Spike → LIF → SEW-ResNet → rate readout)
    ↓
src/train_pilot.py → 10-epoch training with surrogate gradients, per-epoch metrics logging
    ↓
eval/evaluate.py → Top-1 acc, grad norms, firing rates, saturation, pass/fail
```

## Key Files
| File | Role | Modifiable? | Description |
|------|------|-------------|-------------|
| eval/evaluate.py | Evaluation | 🔒 Fixed | All metric computation, pass/fail vs ACCEPTANCE_CRITERIA |
| data/prepare.py | Data | 🔒 Fixed | LOD download + RAW Bayer packing + metadata extraction |
| src/model.py | Model | 🔄 Variable | SNN frontend definition (encoder + LIF + SEW-ResNet) |
| src/dataset.py | Data loader | 🔄 Variable | PyTorch dataset + augmentation |
| src/train_pilot.py | Training | 🔄 Variable | Main training loop with SG + per-epoch metrics |
| configs/config.yaml | Config | 🔄 Variable | All hyperparameters |

## Code Levers (from idea)
- Lever 1: `src/model.py::PhotonToSpikeEncoder` — ALGO — Poisson→Bernoulli spike generation from RAW photon counts
- Lever 2: `src/model.py::LIFNeuron` — CODE — Learnable τ, θ with ATan surrogate gradient
- Lever 3: `src/model.py::SEWResNetBlock` — CODE — Spike-element-wise ResNet block (spatial feature extraction)
- Lever 4: `src/model.py::CenterSurround` — CODE — DoG-initialized center-surround conv (edge detection prior)
- Lever 5: `src/train_pilot.py::theta_warmup` — PARAM — Threshold warmup 0.3→0.5 over 3 epochs

## Red Line Constraints in Code
- R1 (metrics frozen): `eval/evaluate.py` metric definitions frozen after review
- R3 (no hardcoded outputs): model predictions from real forward pass only
- R5 (split fixed): `data/prepare.py` 80/10/10 split hardcoded, not configurable
- R6 (data fixed): `data/prepare.py` output frozen after preparation, augmentation is online only

## Modification History
| Date | Modification | Granularity | File | Effect |
|------|-------------|-------------|------|--------|
| 2026-08-18 | Initial implementation | ALGO | All | Phase 0 pilot code |
| 2026-08-18 | Fix theta learnable bug | CODE | model.py | LIFNeuron now uses self.theta (Parameter) in forward; warmup via set_theta_warmup() overrides theta.data |
| 2026-08-18 | Fix R5 violation | CODE | prepare.py | Added assertion: split must be [0.8, 0.1, 0.1] |
| 2026-08-18 | Fix firing rate computation | CODE | model.py | Now computed from actual spike outputs stored during forward, not final v_mem |
| 2026-08-18 | Fix saturation rate computation | CODE | model.py | Now computed from accumulated saturation counts over T steps |
| 2026-08-18 | Fix loss monotonicity check | CODE | train_pilot.py | Now checks ≥70% consecutive pairs decreasing, not just endpoints |
| 2026-08-18 | Fix surrogate gradient impl | CODE | model.py | ATan/Sigmoid now use torch.autograd.Function with proper forward/backward |
