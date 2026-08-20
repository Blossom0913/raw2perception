# Round 2 Refinement (Final)

## Problem Anchor
[Verbatim from round 0 — unchanged throughout]

## Anchor Check
- Original bottleneck: ISP introduces latency, info loss, power. Replace with physically-grounded SNN.
- Revised method still addresses it: yes — encoding, architecture, and training all serve this goal.
- Drift: NONE.

## Simplicity Check
- Dominant contribution: photon-to-spike encoding (unchanged, sharpened)
- Components removed: deterministic mode, Dark-ISP distillation, 3-stage training
- Remaining mechanism is minimal: 3 SNN layers + 1 calibration layer + frozen ANN

## Changes Made (Round 2)

### 1. Reconstruction decoder specified
- Reviewer said: decoder architecture not specified
- Action: 2-layer transposed conv (128→32→4, stride=2 each → 4× upsampling), L1 loss on normalized RAW photon counts. Added to method section.
- Impact: fully implementable

### 2. Feasibility pilot added
- Reviewer said: no evidence SG converges for this setup
- Action: added Phase 0 pilot — 8-class classification on LOD with SNN frontend + linear classifier, 10 epochs, to verify SG convergence before detection training
- Impact: reduces implementation risk, provides early signal

### 3. Learnable LIF reframed
- Reviewer said: "learnable LIF parameters" feels too minor as contribution
- Action: reframed as "adaptive temporal dynamics" — SNN adapts integration window to scene noise level. Presented as design choice, not separate contribution.
- Impact: cleaner contribution focus

## Revised Proposal (Final Version)

# Photon-to-Spike: Brain-Inspired RAW Image Perception via Neuromorphic Spike Encoding

## Problem Anchor
- **Bottom-line problem**: Traditional ISP pipelines introduce 10–50 ms latency, irreversible information loss (14-bit → 8-bit), and 100–500 mW power before perception begins. RAW-domain methods replace ISP with ANN preprocessors (Dark-ISP, GenISP, RAW-Adapter) that still run on power-hungry GPUs. No method exploits the physical homology between RAW photon counts and biological spike generation.
- **Must-solve bottleneck**: RAW-to-features frontend that (a) preserves linear radiometric info, (b) operates at sub-mW on neuromorphic hardware, (c) produces ANN-compatible features, (d) handles low-light noise without explicit denoising.
- **Non-goals**: Not full SNN detector. Not neuromorphic chip deployment. Not event-camera. Not claiming SNN accuracy superiority.
- **Constraints**: LOD (2,230 img, 8 cls), PASCALRAW (4,259 img, 3 cond). 2× RTX 4090. SpikingJelly + mmdetection. 3–4 months.
- **Success condition**: ≥95% of Dark-ISP mAP on LOD at ≥10× fewer theoretical operations, with physics-grounded encoding.

## Contribution Focus
- **Dominant**: Photon-to-spike encoding — maps RAW photon counts (Poisson) to stochastic Bernoulli spike trains. Poisson noise IS the spike mechanism, not a nuisance. LIF accumulation over T i.i.d. samples provides √T denoising.
- **Supporting**: Hybrid SNN-ANN architecture with adaptive temporal dynamics (learnable LIF τ, θ) and calibrated feature bridge.
- **Non-contributions**: Not new neuron model, not new detector, not hardware impl, not event-camera.

## Method

### Architecture

```
CMOS RAW (Bayer RGGB, 12-14 bit)
    │
    ▼
[1. Photon-to-Spike Encoder]  (0 params)
    │  x' = (x - black_level) / gain
    │  λ = clip(x' / 2^bit_depth, 0, 1)
    │  s[t] ~ Bernoulli(λ), t=1..T  (i.i.d.)
    │  Gradient: STE (∂s/∂λ = 1)
    │  Output: S ∈ {0,1}^{H×W×4×T}
    │
    ▼
[2. Center-Surround SNN]  (DoG-init conv + adaptive LIF)
    │  Conv2d(3×3, 4→32, DoG init) → LIF(τ, θ learnable)
    │  V[t] = τ·V[t-1] + (1-τ)·input[t]; fire if V>θ, reset V
    │  Surrogate: ATan, g(V) = 1/(π(1+(αV)²)), α=2
    │  Params: 1,152 (conv) + 2 (τ,θ) = 1,154
    │
    ▼
[3. SEW-ResNet Blocks]  (2 blocks)
    │  B1: SEW-Conv(3×3, 32→64, s=2) → LIF → SEW-Conv(3×3, 64→64) → LIF → +
    │  B2: SEW-Conv(3×3, 64→128, s=2) → LIF → SEW-Conv(3×3, 128→128) → LIF → +
    │  Adaptive LIF per block (learnable τ, θ)
    │  Params: ~35K
    │  Ablation: SpikFormer blocks (SNN Transformer)
    │
    ▼
[4. Rate Readout + Calibration]
    │  R = Σ_t spike[t] / T  ∈ [0,1]
    │  F = DWConv(3×3, 128) → BN → GELU
    │  Params: ~1.4K
    │
    ▼
[5. ANN Detector]  (ResNet-50, COCO pretrained)
    │  Conv1 replaced: 3→64 (7×7, s=2) → 128→64 (3×3, s=1)
    │  Backbone: frozen + LoRA (rank=8)
    │  FPN + RPN + head: fine-tuned
    │  Output: detections
```

Total new params: ~0.06M (inference). Reconstruction decoder (training only): ~0.02M.

### Photon-to-Spike Encoding (Core Mechanism)

RAW pixel `x` is a Poisson(λ) sample where λ = radiance × exposure × QE × gain.

**Encoding** (0 params):
1. `x' = x - black_level` (per-channel, from metadata)
2. `x'' = x' / gain` (photon count estimate)
3. `λ = clip(x'' / 2^bit_depth, 0, 1)` (firing probability)
4. `s[t] ~ Bernoulli(λ)` for t=1..T (i.i.d. sampling)
5. Gradient: `∂s/∂λ = 1` (straight-through estimator)

**Physical insight**: Poisson noise in RAW → spike generation noise. Not adding noise — interpreting photon uncertainty as spike timing. Bernoulli trials are i.i.d. → LIF accumulation gives SNR ∝ √T (equivalent to multi-frame averaging within single exposure).

### Adaptive LIF (Design Choice)

Learnable τ (membrane time constant) and θ (firing threshold) per layer:
- τ initialized to 0.25 (suitable for T=4), θ to 0.5
- Both differentiable, trained via SG
- **Adaptive temporal dynamics**: in low-light (low λ, sparse spikes), training can lower θ → more sensitive firing; in bright scenes, raise θ → noise rejection. τ controls integration window — longer τ accumulates more frames for denoising.

### Center-Surround Initialization

3×3 conv initialized with DoG (Difference of Gaussians) weights mimicking retinal ganglion cell receptive fields:
- Center: excitatory (positive weights)
- Surround: inhibitory (negative weights)
- Made learnable — fine-tuned via SG
- Effect: uniform regions → no spike (noise suppression); edges → strong spike (signal preservation)

### Reconstruction Decoder (Training Only)

2-layer transposed convolution decoder for Phase A training:
- TransConv(3×3, 128→32, stride=2) → LIF → TransConv(3×3, 32→4, stride=2)
- 4× spatial upsampling (matching SNN's 4× downsampling)
- L1 loss: `L_recon = ||decode(R) - X_normalized||₁` where X_normalized = (x - black_level) / (gain × 2^bit_depth)
- Discarded at inference

### Training Recipe

**Data augmentation** (RAW domain):
- Gain scaling: photon counts × factor ∈ [0.5, 2.0] (exposure variation simulation)
- Black level jitter: ±2 LSB
- Spatial: random crop, horizontal flip
- Synthetic RAW: Unprocessing [Brooks 2019] from ImageNet sRGB → expand training set 10×

**Phase 0: Feasibility pilot** (10 epochs, ~5 GPU-hours)
- SNN frontend + linear classifier (128→8 classes)
- Classification loss only (cross-entropy)
- Purpose: verify SG convergence before detection
- Gate: if training accuracy < 60%, adjust surrogate/learning rate before proceeding

**Phase A: Reconstruction + Detection curriculum** (epochs 1-10)
- Joint: detection loss (w=0.3) + reconstruction loss (w=0.7)
- L_det = focal loss (cls) + GIoU (reg)
- L_recon = L1(decode(R), X_norm)
- Purpose: SNN learns to preserve RAW info

**Phase B: Detection focus** (epochs 11-60)
- L_det (w=1.0) + L_recon (w=0.1, cosine decay to 0 by epoch 30)
- Decoder discarded after epoch 30

**Optimizer**: AdamW, lr=1e-4 (SNN+calibration), lr=1e-5 (LoRA), cosine schedule, wd=0.05, grad_clip=1.0
**T=4** (primary). Ablation: T=1, 2, 4, 8.
**SG**: ATan surrogate (α=2.0, SpikingJelly default).

### Energy Analysis

| Method | Params | Frontend Ops | Theoretical Energy (45nm) |
|--------|--------|-------------|--------------------------|
| Traditional ISP | fixed | ~50M MAC | ~230 μJ |
| Dark-ISP | 0.136 MB | ~10M MAC | ~46 μJ |
| RAW-Adapter | 0.2-0.8M | ~20M MAC | ~92 μJ |
| Ours (GPU sim) | 0.06M | ~5M MAC (T=4) | ~23 μJ (no real advantage) |
| Ours (neuromorphic) | 0.06M | ~5M AC | ~0.5 μJ (460× less than ISP) |

GPU validation = method verification. Energy benefit materializes on neuromorphic hardware (Speck/Loihi).

### Failure Modes

1. **SG instability**: monitor grad norm, membrane saturation; mitigate: gradient clip, θ warmup (0.3→0.5), fallback ANN-to-SNN conversion
2. **Feature mismatch**: KL divergence check; mitigate: stronger calibration, optional output distillation from Dark-ISP+R50
3. **Low-light no spikes**: firing rate < 5%; mitigate: adaptive θ (lower for dark), increase T
4. **Bayer imbalance**: G fires 2× R/B; mitigate: per-channel normalization

## Validation

### Claim 1: Competitive accuracy at lower theoretical energy
- **Task**: Detection on LOD (low-light + normal)
- **Baselines**: Dark-ISP+R50 (70.4), RAW-Adapter+R50 (62.2), SFAE (39.7), Direct RAW+R50 (49.1), μ-law+R50
- **Ablations** (8 configs):
  | Config | Encoding | T | Arch |
  |--------|----------|---|------|
  | 1 (main) | Poisson | 4 | SEW-ResNet |
  | 2 | μ-law | - | ANN (no SNN) |
  | 3 | Poisson | 1 | SEW-ResNet |
  | 4 | Poisson | 8 | SEW-ResNet |
  | 5 | Direct (pixel→V) | 4 | SEW-ResNet |
  | 6 | Poisson | 4 | SpikFormer |
  | 7 | Poisson | 4 | SEW-ResNet (no center-surround) |
  | 8 | Poisson | 4 | SEW-ResNet (no learnable LIF) |
- **Metrics**: mAP (primary), AC ops (secondary)
- **Expected**: mAP ≥ 66.9, AC ops ≤ 5M

### Claim 2: Poisson encoding + LIF denoising
- **Task**: LOD-dark subset
- **Baselines**: Configs 1, 3, 4, 5 (Poisson T=1/4/8 vs Direct)
- **Metrics**: mAP-dark, firing rate, feature SNR
- **Expected**: T=4 > T=1 by ≥2 mAP; SNR ∝ √T

## Compute
- **GPU-hours**: ~500 (pilot 5h + 8 configs × 50h + PASCALRAW 50h + debug 100h)
- **Data**: LOD + PASCALRAW (public) + synthetic RAW (Unprocessing, 10× expansion)
- **Timeline**: M1: impl + pilot. M2: LOD. M3: ablations + PASCALRAW + energy. M4: paper.
