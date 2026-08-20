# Round 1 Refinement

## Problem Anchor
[Verbatim from round 0]
- **Bottom-line problem**: Traditional camera ISP pipelines introduce 10–50 ms latency, irreversible information loss (14-bit → 8-bit), and unnecessary power consumption (100–500 mW) before any perception task begins. Existing RAW-domain perception methods bypass ISP but replace it with ANN-based preprocessors (Dark-ISP: 0.136 MB, GenISP: 0.12M params, RAW-Adapter: 0.2–0.8M params) that still run on power-hungry GPUs/NPUs. No method exploits the fundamental physical homology between RAW photon counts and biological spike generation.
- **Must-solve bottleneck**: We need a RAW-to-features frontend that (a) preserves RAW's linear radiometric information, (b) operates at sub-milliwatt power on neuromorphic hardware, (c) produces feature representations compatible with pretrained ANN detectors, and (d) handles low-light noise without explicit denoising modules.
- **Non-goals**: (1) We are NOT building a full SNN detector — the backend remains a standard ANN (YOLO/DINO) for accuracy and compatibility. (2) We are NOT targeting neuromorphic chip deployment in the first paper — we validate on GPU with SNN simulation, and discuss hardware path as analysis. (3) We are NOT doing event-camera fusion — this is purely about CMOS RAW data. (4) We are NOT claiming SNN superiority over ANN in accuracy — the claim is energy-efficiency with competitive accuracy.
- **Constraints**: Datasets: LOD (2,230 images, 8 classes, low-light), PASCALRAW (4,259 images, 3 classes, cross-sensor). Compute: 2× RTX 4090 or equivalent. Framework: SpikingJelly (PyTorch SNN library) + mmdetection. Timeline: 3–4 months.
- **Success condition**: SNN frontend achieves ≥95% of Dark-ISP detection mAP on LOD while consuming ≥10× less theoretical operations (ops), AND demonstrates principled photon-to-spike encoding that is grounded in physics (not mere analogy).

## Anchor Check
- **Original bottleneck**: ISP introduces latency, information loss, and power consumption. We replace ISP with a physically-grounded SNN frontend.
- **Why the revised method still addresses it**: The revision sharpens the encoding (stochastic-only), modernizes the architecture (learnable LIF, calibration layer), and fixes training stability. The core photon-to-spike principle is preserved.
- **Reviewer suggestions rejected as drift**: None — all suggestions stay within the anchor.

## Simplicity Check
- **Dominant contribution after revision**: Photon-to-spike encoding (stochastic Bernoulli, physically grounded) remains the single dominant contribution.
- **Components removed or merged**:
  - Removed "deterministic mode" encoding → only stochastic Bernoulli + STE
  - Merged 3-stage training → 2-stage (curriculum: reconstruction→detection)
  - Removed all color opponency mentions
- **Reviewer suggestions rejected as unnecessary complexity**: Multi-scale temporal encoding (deferred — adds complexity without clear payoff for a 3-layer SNN).
- **Why the remaining mechanism is still the smallest adequate route**: One encoding + one SNN frontend (3 layers) + one bridge layer + frozen ANN detector. No attention, no multi-modal, no event cameras.

## Changes Made

### 1. Encoding simplified to stochastic-only
- Reviewer said: deterministic mode is unclear and adds complexity
- Action: dropped deterministic mode entirely. Only stochastic Bernoulli sampling with straight-through estimator (STE) for gradient
- Impact: cleaner physics story, principled √T denoising (i.i.d. Bernoulli trials)

### 2. SNN-ANN bridge specified
- Reviewer said: channel count and alignment unspecified
- Action: SNN outputs 128-channel feature maps. Replace first conv of ResNet-50 (3→64) with (128→64) conv. Add a lightweight calibration layer (depthwise conv + BN + GELU, ~0.01M params)
- Impact: concrete interface, better feature alignment

### 3. Training restructured
- Reviewer said: Stage 1 distillation from Dark-ISP is mismatched (different feature spaces)
- Action: replaced with curriculum training — joint reconstruction decoder (lightweight, discarded at inference) + detection loss with decaying reconstruction weight
- Impact: cleaner, self-contained training, no dependency on Dark-ISP teacher

### 4. Modernization: learnable LIF + SpikFormer ablation
- Reviewer said: SEW-ResNet and ATan are from 2021; should leverage 2024+ advances
- Action: (a) learnable membrane time constant τ and firing threshold θ (differentiable LIF). (b) Add SpikFormer as ablation option against SEW-ResNet
- Impact: more modern, better adaptability, still lightweight (τ and θ are ~2 scalars per layer)

### 5. GPU-hour estimate corrected
- Reviewer said: 60 configs × 50 GPU-hours = 3000, not 200-400
- Action: reduced to 8 primary configs + 50 main training + 50 PASCALRAW = ~500 GPU-hours
- Impact: realistic compute budget

### 6. Energy analysis specified
- Reviewer said: energy claim is only theoretical on GPU, needs concrete metric
- Action: add operations count table (MAC vs AC ops, theoretical energy at 45nm: 1 MAC ≈ 4.6pJ, 1 SNN AC op ≈ 0.1pJ on neuromorphic)
- Impact: quantitative energy comparison

### 7. Data augmentation added
- Reviewer said: 2,230 images is too small
- Action: RAW-domain augmentation (random gain scaling, black level jitter, spatial crop+flip). Use Unprocessing to synthesize additional RAW from sRGB datasets
- Impact: more robust training

## Revised Proposal

# Research Proposal: Photon-to-Spike — Brain-Inspired RAW Image Perception via Neuromorphic Spike Encoding

## Problem Anchor
[Same as above — verbatim]

## Method Thesis
A spiking neural network frontend, grounded in the physical homology between RAW photon counts and biological spike generation, can replace the ISP pipeline for object detection while achieving competitive accuracy at 10× lower theoretical energy.

## Contribution Focus
- **Dominant contribution**: A physically-grounded photon-to-spike encoding scheme that maps RAW photon counts to stochastic Bernoulli spike trains, establishing that Poisson noise in RAW data is the natural physical basis for spike generation (not a nuisance to suppress). LIF temporal accumulation over T i.i.d. samples provides principled denoising with SNR ∝ √T.
- **Supporting contribution**: A hybrid SNN-ANN architecture with learnable LIF parameters, where a lightweight SNN frontend replaces the ISP and feeds calibrated feature maps to a pretrained ANN detector.
- **Explicit non-contributions**: Not a new neuron model. Not a new detector. Not a hardware implementation. Not an event-camera method.

## Proposed Method

### Complexity Budget
- **Frozen / reused**: ANN detector backbone (ResNet-50 from COCO pretrained). Detection head (FPN + RPN).
- **New trainable components**:
  1. Photon-to-Spike encoder (0 params — physics-based)
  2. SNN frontend: 3 layers with learnable LIF (τ, θ) + center-surround init + SEW-ResNet blocks (~0.05M params)
  3. Calibration layer: depthwise conv + BN + GELU (~0.01M params)
  4. Reconstruction decoder (training only, discarded at inference): 2-layer deconv (~0.02M params)
  - Total new params: ~0.08M (training), ~0.06M (inference)
- **Excluded**: STDP, event cameras, attention, multi-scale temporal encoding, hardware co-design.

### System Overview

```
CMOS RAW (Bayer RGGB, 12-14 bit)
    │
    ▼
[1. Photon-to-Spike Encoder]  (0 learnable params, physics-based)
    │  x' = (x - black_level) / gain     ← black level + gain normalization
    │  λ = x' / 2^bit_depth              ← Poisson rate ∈ [0,1]
    │  s[t] ~ Bernoulli(λ), t=1..T       ← i.i.d. stochastic sampling
    │  Gradient: ∂s/∂λ = 1 (straight-through estimator)
    │  Output: S ∈ {0,1}^{H×W×4×T}
    │
    ▼
[2. Center-Surround SNN Layer]  (lateral inhibition, learnable DoG init)
    │  Conv2d(3×3, 4→32, DoG init) → Learnable-LIF
    │  LIF: V[t] = τ·V[t-1] + (1-τ)·(W*S[t]); if V>θ: fire, V←0
    │  τ, θ: learnable scalars per layer (differentiable)
    │  Output: spike feature ∈ {0,1}^{H×W×32×T}
    │
    ▼
[3. SEW-ResNet Feature Blocks]  (2 blocks, multi-scale)
    │  Block1: SEW-Conv(3×3, 32→64, stride=2) → LIF → SEW-Conv(3×3, 64→64) → LIF → residual
    │  Block2: SEW-Conv(3×3, 64→128, stride=2) → LIF → SEW-Conv(3×3, 128→128) → LIF → residual
    │  Temporal denoising: LIF accumulation over T i.i.d. samples → SNR ∝ √T
    │  Output: spike feature ∈ {0,1}^{H/4×W/4×128×T}
    │  Ablation alternative: SpikFormer blocks (SNN Transformer, ICCV 2023)
    │
    ▼
[4. Rate Readout + Calibration]  (spike rate → ANN-compatible features)
    │  R = Σ_t spike[t] / T  ∈ [0,1]    ← rate coding readout
    │  F = DepthwiseConv(3×3, 128→128) → BN → GELU  ← calibration (~0.01M params)
    │  Output: F ∈ R^{H/4×W/4×128}
    │
    ▼
[5. ANN Detector]  (ResNet-50, COCO pretrained, modified first conv)
    │  Conv1: replaced 3→64 with 128→64 (stride=1, since already downsampled)
    │  Rest of ResNet-50: frozen backbone + LoRA (rank=8) on layers 2-4
    │  FPN + RPN + detection head: fully fine-tuned
    │  Output: detection results (boxes, scores, classes)
    │
    ▼
Detection Results
```

### Core Mechanism: Photon-to-Spike Encoding

**Input**: RAW Bayer image `X ∈ N^{H×W×4}` (RGGB packed, 12-14 bit).

**Physics**: Each pixel `x` is a sample from Poisson(λ) where `λ = L · t_exp · QE · g_iso`. The Poisson variance equals the mean: `σ² = λ`. In low light, λ is small → high relative noise (SNR = √λ).

**Encoding** (no learnable parameters):
1. Black level subtraction: `x' = x - black_level` (per-channel, from metadata)
2. Gain normalization: `x'' = x' / gain` (convert to photon count estimate)
3. Poisson rate mapping: `λ_i = clip(x''_i / 2^bit_depth, 0, 1)` (normalize to firing probability)
4. Stochastic spike generation: For each time step `t ∈ {1,...,T}`:
   - `s[t] ~ Bernoulli(λ_i)` — i.i.d. samples from the same Poisson distribution that generated the RAW data
   - Gradient: straight-through estimator `∂s/∂λ = 1`

**Key physical insight**: The Poisson noise in RAW data IS the spike generation noise. We are not adding noise — we are interpreting the existing photon count uncertainty as spike timing uncertainty. The Bernoulli trials are i.i.d. given λ, so LIF accumulation over T steps recovers the rate with SNR improving as √T — this is mathematically equivalent to multi-frame averaging, but achieved within a single exposure's encoding window.

**Output**: Spike tensor `S ∈ {0,1}^{H×W×4×T}`.

### Center-Surround SNN Layer with Learnable LIF

**Learnable LIF neuron** (differentiable):
```
V[t] = τ · V[t-1] + (1 - τ) · input[t]
if V[t] > θ:
    spike[t] = 1
    V[t] = V_reset (=0)
else:
    spike[t] = 0
# Surrogate gradient (ATan): ∂spike/∂V = 1/(π(1 + (π·V/2)²)) for all V
```
- τ (membrane time constant): learnable, initialized to 0.25 (fast decay, suitable for T=4)
- θ (firing threshold): learnable, initialized to 0.5

**Center-surround convolution**: Initialized with DoG weights (biological receptive field), made learnable. 3×3 conv, 4→32 channels = 1,152 params. Uniform regions produce no spikes (center cancels surround), edges produce strong spikes.

### SEW-ResNet Feature Blocks

2 blocks of Spiking Element-wise ResNet (SEW-ResNet):
- Each: Conv(3×3) → LIF → Conv(3×3) → LIF → element-wise add (residual)
- Channels: 32→64 (stride 2) → 64→128 (stride 2)
- Total params: ~0.035M

**Temporal denoising**: Over T=4 i.i.d. Bernoulli samples, LIF membrane potential accumulates consistent signal while random noise averages out. SNR improvement: √T = 2× at T=4. At readout: `R = Σ spike[t] / T`.

**Ablation**: Replace SEW-ResNet blocks with SpikFormer blocks (SNN self-attention) to test whether attention improves feature quality.

### Calibration Layer

Replace the naive BatchNorm with a lightweight calibration:
- DepthwiseConv2d(3×3, 128) → BatchNorm → GELU
- Params: 128×9 = 1,152 + 128×2 (BN) = 1,408
- Purpose: align SNN feature distribution with ANN's expected input statistics (learned, not heuristic)

**ANN integration**: Replace ResNet-50's first conv (originally Conv2d(7×7, 3→64, stride=2)) with Conv2d(3×3, 128→64, stride=1) — the SNN has already done spatial downsampling (4×), so the first ANN conv doesn't need to downsample.

### Training Recipe

**Data augmentation** (RAW domain):
- Random gain scaling: multiply photon counts by factor ∈ [0.5, 2.0] (simulates exposure variation)
- Black level jitter: ±2 LSB
- Spatial: random crop (multi-scale), horizontal flip
- Synthetic RAW: use Unprocessing [Brooks 2019] to convert sRGB images to synthetic RAW for data expansion

**Curriculum training** (merged 2-stage):
- **Phase A (epochs 1-10): reconstruction focus**
  - Joint training with detection loss (weight=0.3) + reconstruction loss (weight=0.7)
  - Reconstruction decoder: 2-layer transposed conv (128→32→4), L1 loss on reconstructed RAW
  - Purpose: SNN learns to preserve RAW information in features
- **Phase B (epochs 11-60): detection focus**
  - Detection loss (weight=1.0) + reconstruction loss (weight=0.1, decaying)
  - Reconstruction decoder still attached (weight → 0 by epoch 30)
  - At inference: decoder discarded

**Optimizer**: AdamW, lr=1e-4 (SNN + calibration), lr=1e-5 (ANN LoRA), cosine schedule, weight decay=0.05

**T=4 time steps** (primary). Ablation: T=1, 2, 4, 8.

**Surrogate gradient**: ATan surrogate: `g(V) = 1/(π(1 + (α·V)²))` with α=2.0 (default in SpikingJelly).

### Energy Analysis

| Method | Frontend Params | MAC Ops (frontend) | AC Ops (frontend) | Theoretical Energy (45nm) |
|--------|----------------|-------------------|------------------|--------------------------|
| Traditional ISP | N/A (fixed) | ~50M MACs | 0 | ~230 μJ (50M × 4.6pJ) |
| Dark-ISP | 0.136 MB | ~10M MACs | 0 | ~46 μJ |
| RAW-Adapter | 0.2-0.8M | ~20M MACs | 0 | ~92 μJ |
| Photon-to-Spike (ours, GPU) | 0.06M | ~5M MACs (T=4 simulation) | 0 | ~23 μJ (GPU, no advantage) |
| Photon-to-Spike (ours, neuromorphic) | 0.06M | 0 (no MAC) | ~5M AC ops | ~0.5 μJ (5M × 0.1pJ) |

**Key point**: On GPU, the SNN simulation has no energy advantage (spikes simulated as float operations). The energy advantage materializes only on neuromorphic hardware (Speck, Loihi). We report theoretical AC operation count as a proxy for neuromorphic energy.

### Failure Modes and Diagnostics

1. **SNN training instability (surrogate gradient)**:
   - Detect: gradient norm per layer; membrane potential saturation rate
   - Mitigate: gradient clipping (max_norm=1.0), threshold warmup (start θ=0.3, increase to 0.5 over 10 epochs)
   - Fallback: ANN-to-SNN conversion (train ANN frontend, then convert to SNN via channel-norm)

2. **Feature distribution mismatch**:
   - Detect: KL divergence between SNN feature distribution and ANN expected input
   - Mitigate: stronger calibration (add 1-layer MLP), or feature distillation from a frozen RAW-Adapter teacher
   - Diagnostic: t-SNE of SNN features vs Dark-ISP features

3. **Low-light failure (no spikes)**:
   - Detect: firing rate < 5% → signal degradation
   - Mitigate: adaptive threshold (lower θ for dark images, based on mean RAW value)
   - Physical insight: dark images have low λ → sparse but informative spikes → more T steps recover signal

4. **Bayer channel imbalance**:
   - G channel fires ~2× more than R/B (2 green pixels in RGGB)
   - Mitigation: per-channel normalization in encoding (divide by channel mean)

### Novelty and Elegance Argument

**Closest work**: Dark-ISP (ANN ISP replacement), U-Net SNN (SNN for image restoration, not RAW), EeveeDark (BNN+Event+RAW enhancement, not detection).

**Exact novelty**:
1. First physical mapping from RAW photon counts to SNN spikes (Poisson → Bernoulli)
2. First SNN as ISP replacement for ANN detection
3. First use of LIF temporal accumulation as principled single-frame denoising (√T improvement from i.i.d. sampling)
4. Learnable LIF parameters (τ, θ) for RAW-domain adaptation

**Why focused**: One encoding (photon-to-spike) + one architecture (3-layer SNN + calibration + frozen ANN) + one claim (competitive accuracy, lower theoretical energy). The elegance is the physical insight: Poisson noise is the spike mechanism.

## Claim-Driven Validation Sketch

### Claim 1 (Main): SNN frontend achieves competitive accuracy at lower theoretical energy
- **Experiment**: Detection on LOD (low-light + normal)
- **Baselines**: Dark-ISP+R50 (70.4), RAW-Adapter+R50 (62.2), SFAE (39.7), Direct RAW+R50 (49.1), μ-law+R50 (no ISP)
- **Primary ablations** (8 configs):
  - Encoding: Poisson stochastic vs μ-law (no SNN)
  - T: 1, 4, 8
  - Architecture: SEW-ResNet vs SpikFormer (at T=4 only)
- **Metric**: mAP (primary), theoretical AC ops (secondary)
- **Expected**: mAP ≥ 66.9 (95% of Dark-ISP), AC ops ≤ 5M (vs Dark-ISP 10M MACs)

### Claim 2 (Supporting): Poisson encoding + LIF accumulation provides principled denoising
- **Experiment**: LOD-dark subset only
- **Baselines**: (a) SNN+Poisson+T=1, (b) SNN+Poisson+T=4, (c) SNN+Poisson+T=8, (d) SNN+direct encoding (pixel→V_mem)+T=4
- **Metric**: mAP on dark subset, spike firing rate, SNR (measured as feature variance / noise variance)
- **Expected**: T=4 outperforms T=1 by ≥2 mAP; T=8 outperforms T=4 by ≥1 mAP; SNR ∝ √T

## Experiment Handoff Inputs
- **Must-prove**: (1) mAP ≥ 66.9 on LOD. (2) Poisson+T=4 > μ-law on dark subset.
- **Ablations**: 8 primary configs (2 encodings × 3 T × 1 arch + 1 SpikFormer)
- **Datasets**: LOD (primary), PASCALRAW (cross-sensor generalization)
- **Risk**: SG training convergence (mitigated by warmup + curriculum)

## Compute & Timeline
- **GPU-hours**: ~500 (8 ablation configs × 50h + 50h main + 50h PASCALRAW + 100h debug)
- **Data**: LOD + PASCALRAW (public), synthetic RAW augmentation via Unprocessing
- **Timeline**: Month 1: implementation + encoding validation. Month 2: LOD training. Month 3: ablations + PASCALRAW + energy analysis. Month 4: paper.
