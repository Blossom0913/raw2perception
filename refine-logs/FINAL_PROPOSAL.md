# Photon-to-Spike: Brain-Inspired RAW Image Perception via Neuromorphic Spike Encoding

## Problem Anchor
- **Bottom-line problem**: Traditional camera ISP pipelines introduce 10–50 ms latency, irreversible information loss (14-bit → 8-bit), and 100–500 mW power consumption before perception begins. RAW-domain perception methods bypass ISP but replace it with ANN preprocessors (Dark-ISP: 0.136 MB, GenISP: 0.12M params, RAW-Adapter: 0.2–0.8M params) that still run on power-hungry GPUs/NPUs. No method exploits the physical homology between RAW photon counts and biological spike generation.
- **Must-solve bottleneck**: A RAW-to-features frontend that (a) preserves RAW's linear radiometric information, (b) operates at sub-milliwatt power on neuromorphic hardware, (c) produces feature representations compatible with pretrained ANN detectors, (d) handles low-light noise without explicit denoising modules.
- **Non-goals**: (1) Not a full SNN detector — backend is standard ANN. (2) Not neuromorphic chip deployment in first paper — GPU validation, hardware path as analysis. (3) Not event-camera fusion. (4) Not claiming SNN accuracy superiority — claim is energy-efficiency with competitive accuracy.
- **Constraints**: LOD (2,230 images, 8 classes), PASCALRAW (4,259 images, 3 conditions). 2× RTX 4090. SpikingJelly + mmdetection. 3–4 months.
- **Success condition**: ≥95% of Dark-ISP mAP on LOD at ≥10× fewer theoretical operations, with physics-grounded encoding.

## Contribution Focus
- **Dominant contribution**: A physically-grounded photon-to-spike encoding that maps RAW photon counts (Poisson-distributed) to stochastic Bernoulli spike trains. The key insight is that Poisson noise in RAW data IS the natural physical basis for spike generation — not a nuisance to suppress. LIF temporal accumulation over T i.i.d. Bernoulli samples provides principled denoising with SNR ∝ √T, mathematically equivalent to multi-frame averaging within a single exposure.
- **Supporting contribution**: A hybrid SNN-ANN architecture with adaptive temporal dynamics (learnable LIF parameters) and a calibrated feature bridge, where a lightweight SNN frontend (~0.06M params) replaces the ISP and feeds pretrained ANN detectors.
- **Non-contributions**: Not a new neuron model. Not a new detector. Not a hardware implementation. Not an event-camera method.

## Proposed Method

### Architecture Overview

```
CMOS RAW (Bayer RGGB, 12-14 bit)
    │
    ▼
[1. Photon-to-Spike Encoder]  (0 learnable params — physics-based)
    │  x' = (x - black_level) / gain           ← black level + gain normalization
    │  λ = clip(x' / 2^bit_depth, 0, 1)        ← Poisson rate ∈ [0,1]
    │  s[t] ~ Bernoulli(λ), t=1..T             ← i.i.d. stochastic sampling
    │  Gradient: ∂s/∂λ = 1 (straight-through estimator)
    │  Output: S ∈ {0,1}^{H×W×4×T}
    │
    ▼
[2. Center-Surround SNN Layer]  (DoG-init conv + adaptive LIF)
    │  Conv2d(3×3, 4→32, DoG init) → LIF(τ, θ learnable)
    │  V[t] = τ·V[t-1] + (1-τ)·input[t]; fire if V>θ, reset V←0
    │  Surrogate gradient: ATan, g(V) = 1/(π(1+(αV)²)), α=2
    │  Uniform regions → no spike (noise suppression); edges → spike (signal)
    │  Params: 1,152 (conv) + 2 (τ,θ)
    │
    ▼
[3. SEW-ResNet Feature Blocks]  (2 blocks, multi-scale)
    │  B1: SEW-Conv(3×3, 32→64, s=2) → LIF → SEW-Conv(3×3, 64→64) → LIF → +
    │  B2: SEW-Conv(3×3, 64→128, s=2) → LIF → SEW-Conv(3×3, 128→128) → LIF → +
    │  Adaptive LIF per block (learnable τ, θ)
    │  Temporal denoising: LIF accumulates T i.i.d. samples → SNR ∝ √T
    │  Params: ~35K
    │  Ablation alternative: SpikFormer blocks (SNN Transformer, ICCV 2023)
    │
    ▼
[4. Rate Readout + Calibration]
    │  R = Σ_t spike[t] / T  ∈ [0,1]           ← rate coding readout
    │  F = DWConv(3×3, 128) → BN → GELU        ← calibration layer
    │  Params: ~1.4K
    │
    ▼
[5. ANN Detector]  (ResNet-50, COCO pretrained)
    │  Conv1 replaced: (3→64, 7×7, s=2) → (128→64, 3×3, s=1)
    │  Backbone: frozen + LoRA (rank=8) on layers 2-4
    │  FPN + RPN + detection head: fine-tuned
    │  Output: detection results (boxes, scores, classes)
```

**Total new params**: ~0.06M (inference). Reconstruction decoder (training only): ~0.02M.

### Core Mechanism: Photon-to-Spike Encoding

**Input**: RAW Bayer image `X ∈ N^{H×W×4}` (RGGB packed, 12-14 bit integers).

**Physics**: Each pixel `x` is a sample from Poisson(λ) where `λ = L · t_exp · QE · g_iso` (scene radiance × exposure × quantum efficiency × analog gain). Poisson variance equals the mean: `σ² = λ`. In low light, λ is small → high relative noise (SNR = √λ).

**Encoding** (no learnable parameters):
1. **Black level subtraction**: `x' = x - black_level` (per-channel, from sensor metadata)
2. **Gain normalization**: `x'' = x' / gain` (convert to photon count estimate)
3. **Poisson rate mapping**: `λ_i = clip(x''_i / 2^bit_depth, 0, 1)` (normalize to [0,1] firing probability)
4. **Stochastic spike generation**: For each time step `t ∈ {1,...,T}`:
   - `s[t] ~ Bernoulli(λ_i)` — i.i.d. samples from the same Poisson distribution that generated the RAW data
   - Gradient: straight-through estimator `∂s/∂λ = 1`

**Key physical insight**: The Poisson noise in RAW data IS the spike generation noise. We are not adding noise — we are interpreting the existing photon count uncertainty as spike timing uncertainty. The Bernoulli trials are i.i.d. given λ, so LIF accumulation over T steps recovers the rate with SNR improving as √T — mathematically equivalent to multi-frame averaging, but achieved within a single exposure's encoding window.

**Output**: Spike tensor `S ∈ {0,1}^{H×W×4×T}`.

**Why this is novel**: No prior work has established the physical mapping from RAW photon counts to SNN spikes. SNN vision works use arbitrary encoding on RGB images. RAW works use heuristic perceptual encoding (μ-law, PQ, PU21). Our encoding is derived from physics: the same Poisson process that generates photons generates our spikes.

### Adaptive LIF Neuron (Design Choice)

Learnable membrane time constant τ and firing threshold θ per layer:
```
V[t] = τ · V[t-1] + (1 - τ) · input[t]
if V[t] > θ: spike[t] = 1, V[t] = 0
else: spike[t] = 0
# Surrogate gradient (ATan): ∂spike/∂V = 1/(π(1 + (α·V)²)), α=2
```
- τ initialized to 0.25, θ to 0.5 (both learnable, differentiable)
- **Adaptive temporal dynamics**: in low-light (sparse spikes), training lowers θ → sensitive firing; in bright scenes, raises θ → noise rejection. τ controls integration window — longer τ accumulates more for denoising.

### Center-Surround Initialization

3×3 conv initialized with DoG (Difference of Gaussians) weights mimicking retinal ganglion cell receptive fields. Center excitatory, surround inhibitory. Made learnable, fine-tuned via surrogate gradients. Effect: uniform regions produce no spikes (natural noise suppression), edges produce strong spikes (signal preservation). Replaces ISP denoising + edge enhancement in one layer.

### SEW-ResNet Feature Blocks

2 Spiking Element-wise ResNet blocks: Conv → LIF → Conv → LIF → residual add. Channels 32→64→128, stride-2 downsampling. ~35K params. Temporal denoising via LIF accumulation over T i.i.d. samples.

**Ablation**: Replace with SpikFormer blocks (SNN self-attention, ICCV 2023) to test attention-based feature extraction.

### Calibration Layer

DepthwiseConv2d(3×3, 128) → BatchNorm → GELU. Aligns SNN spike rate distribution with ANN's expected input statistics. Replaces ResNet-50's first conv (3→64) with (128→64) since SNN already provides 128-channel features at 1/4 spatial resolution.

### Reconstruction Decoder (Training Only)

2-layer transposed convolution for Phase A training:
- TransConv(3×3, 128→32, stride=2) → LIF → TransConv(3×3, 32→4, stride=2)
- 4× upsampling (matching SNN's 4× downsampling)
- L1 loss on normalized RAW: `L_recon = ||decode(R) - X_norm||₁`
- Discarded at inference

### Training Recipe

**Data augmentation** (RAW domain):
- Gain scaling: photon counts × factor ∈ [0.5, 2.0] (exposure variation)
- Black level jitter: ±2 LSB
- Spatial: random crop, horizontal flip
- Synthetic RAW: Unprocessing [Brooks 2019] from ImageNet → 10× data expansion

**Phase 0: Feasibility pilot** (10 epochs, ~5 GPU-hours)
- SNN frontend + linear classifier (128→8 classes), cross-entropy loss
- Purpose: verify SG convergence before detection
- Gate: if accuracy < 60%, adjust surrogate/lr before proceeding

**Phase A: Reconstruction + Detection curriculum** (epochs 1-10)
- Joint: detection loss (w=0.3) + reconstruction loss (w=0.7)
- L_det = focal loss (cls) + GIoU (reg)
- L_recon = L1(decode(R), X_norm)

**Phase B: Detection focus** (epochs 11-60)
- L_det (w=1.0) + L_recon (w=0.1, cosine decay to 0 by epoch 30)
- Decoder discarded after epoch 30

**Optimizer**: AdamW, lr=1e-4 (SNN+calibration), lr=1e-5 (LoRA), cosine schedule, wd=0.05, grad_clip=1.0. T=4 time steps (primary).

### Energy Analysis

| Method | Params | Frontend Ops | Theoretical Energy (45nm) |
|--------|--------|-------------|--------------------------|
| Traditional ISP | fixed | ~50M MAC | ~230 μJ |
| Dark-ISP | 0.136 MB | ~10M MAC | ~46 μJ |
| RAW-Adapter | 0.2-0.8M | ~20M MAC | ~92 μJ |
| Ours (GPU simulation) | 0.06M | ~5M MAC (T=4) | ~23 μJ (no real advantage) |
| Ours (neuromorphic HW) | 0.06M | ~5M AC ops | ~0.5 μJ (460× less than ISP) |

GPU validation = method verification. Energy benefit materializes on neuromorphic hardware (Speck/Loihi). We report AC operation count as proxy for neuromorphic energy.

### Failure Modes

1. **SG instability**: monitor gradient norm, membrane saturation; mitigate: gradient clipping, θ warmup (0.3→0.5), fallback ANN-to-SNN conversion
2. **Feature mismatch**: KL divergence check; mitigate: stronger calibration, optional output distillation
3. **Low-light no spikes**: firing rate < 5%; mitigate: adaptive θ, increase T
4. **Bayer imbalance**: G fires 2× R/B; mitigate: per-channel normalization

### Novelty Argument

**Closest work**: Dark-ISP (ANN ISP replacement), U-Net SNN (SNN for dehazing, not RAW), EeveeDark (BNN+Event+RAW enhancement, not detection).

**First to**: (1) map RAW photon counts to SNN spikes via Poisson→Bernoulli, (2) use SNN as ISP replacement for ANN detection, (3) exploit LIF temporal accumulation as principled single-frame denoising (√T from i.i.d. sampling).

## Claim-Driven Validation

### Claim 1 (Main): Competitive accuracy at lower theoretical energy
- **Task**: Detection on LOD (low-light + normal)
- **Baselines**: Dark-ISP+R50 (70.4 mAP), RAW-Adapter+R50 (62.2), SFAE (39.7), Direct RAW+R50 (49.1), μ-law+R50
- **8 ablation configs**:

| Config | Encoding | T | Architecture |
|--------|----------|---|--------------|
| 1 (main) | Poisson stochastic | 4 | SEW-ResNet + center-surround + adaptive LIF |
| 2 | μ-law (no SNN) | — | ANN (control) |
| 3 | Poisson | 1 | SEW-ResNet (no temporal denoising) |
| 4 | Poisson | 8 | SEW-ResNet (more denoising) |
| 5 | Direct (pixel→V_mem) | 4 | SEW-ResNet (no physical encoding) |
| 6 | Poisson | 4 | SpikFormer (attention-based SNN) |
| 7 | Poisson | 4 | SEW-ResNet (no center-surround, plain conv) |
| 8 | Poisson | 4 | SEW-ResNet (fixed LIF, no learnable τ/θ) |

- **Metrics**: mAP (primary), AC ops (secondary)
- **Expected**: mAP ≥ 66.9 (95% of Dark-ISP), AC ops ≤ 5M

### Claim 2 (Supporting): Poisson encoding + LIF denoising
- **Task**: LOD-dark subset
- **Configs**: 1, 3, 4, 5 (Poisson T=1/4/8 vs Direct)
- **Metrics**: mAP-dark, firing rate, feature SNR
- **Expected**: T=4 > T=1 by ≥2 mAP; SNR ∝ √T

## Compute & Timeline
- **GPU-hours**: ~500 (pilot 5h + 8 configs × 50h + PASCALRAW 50h + debug 100h)
- **Data**: LOD + PASCALRAW (public) + synthetic RAW (Unprocessing, 10× expansion)
- **Timeline**: M1: implementation + pilot. M2: LOD training. M3: ablations + PASCALRAW + energy. M4: paper.
