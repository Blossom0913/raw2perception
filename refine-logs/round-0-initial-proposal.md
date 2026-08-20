# Research Proposal: Photon-to-Spike — Brain-Inspired RAW Image Perception via Neuromorphic Spike Encoding

## Problem Anchor
- **Bottom-line problem**: Traditional camera ISP pipelines introduce 10–50 ms latency, irreversible information loss (14-bit → 8-bit), and unnecessary power consumption (100–500 mW) before any perception task begins. Existing RAW-domain perception methods bypass ISP but replace it with ANN-based preprocessors (Dark-ISP: 0.136 MB, GenISP: 0.12M params, RAW-Adapter: 0.2–0.8M params) that still run on power-hungry GPUs/NPUs. No method exploits the fundamental physical homology between RAW photon counts and biological spike generation.
- **Must-solve bottleneck**: We need a RAW-to-features frontend that (a) preserves RAW's linear radiometric information, (b) operates at sub-milliwatt power on neuromorphic hardware, (c) produces feature representations compatible with pretrained ANN detectors, and (d) handles low-light noise without explicit denoising modules.
- **Non-goals**: (1) We are NOT building a full SNN detector — the backend remains a standard ANN (YOLO/DINO) for accuracy and compatibility. (2) We are NOT targeting neuromorphic chip deployment in the first paper — we validate on GPU with SNN simulation, and discuss hardware path as analysis. (3) We are NOT doing event-camera fusion — this is purely about CMOS RAW data. (4) We are NOT claiming SNN superiority over ANN in accuracy — the claim is energy-efficiency with competitive accuracy.
- **Constraints**: Datasets: LOD (2,230 images, 8 classes, low-light), PASCALRAW (4,259 images, 3 classes, cross-sensor). Compute: 2× RTX 4090 or equivalent. Framework: SpikingJelly (PyTorch SNN library) + mmdetection. Timeline: 3–4 months.
- **Success condition**: SNN frontend achieves ≥95% of Dark-ISP detection mAP on LOD while consuming ≥10× less theoretical operations (ops), AND demonstrates principled photon-to-spike encoding that is grounded in physics (not mere analogy).

## Technical Gap

### Where current methods fail
1. **ISP replacement methods (Dark-ISP, GenISP, RAW-Adapter)**: These replace traditional ISP with learnable ANN modules. They achieve strong accuracy (70.4 mAP, 72.1 mAP on LOD) but:
   - Run on GPU/NPU → power consumption 5–50W (vs. biological retina <0.005W)
   - Do not exploit RAW's Poisson noise structure — they treat noise as a nuisance to be removed, not as a physical signal
   - Use perceptual encoding heuristics (μ-law, PQ, PU21) without physical justification — Ke et al. (2024) showed these matter (2–9 dB) but provided no principled derivation
   - Are serial pipelines — Dark-ISP decomposes ISP into linear+nonlinear stages but still processes sequentially

2. **SNN vision methods (SpikingNav, U-Net SNN, CIS-Fuse)**: These demonstrate SNN viability for vision tasks but:
   - Never process CMOS RAW Bayer data — they use event streams, RGB images, or tactile data
   - Use arbitrary encoding (direct pixel → membrane potential) without physical grounding
   - Focus on energy efficiency but don't connect to pretrained ANN backends for high accuracy

3. **The physical homology nobody exploits**: CMOS sensor RAW values are photon counts following Poisson(λ) where λ = scene radiance × exposure × quantum efficiency. Biological retinal photoreceptors are ALSO photon counters — rhodopsin isomerization events follow Poisson statistics. LIF neurons naturally encode rate via Poisson firing. This three-way homology (RAW photon count → biological photoreceptor → LIF firing rate) is a principled physical mapping, not an analogy. No paper has established or exploited this connection.

### Why naive fixes are insufficient
- **Simply using a smaller ANN ISP**: Reduces parameters but doesn't change the fundamental compute paradigm (dense matrix multiplication on GPU).
- **Using event cameras instead of RAW**: Changes the sensor hardware — not applicable to the billions of existing CMOS cameras. Also loses color/static texture information.
- **Direct SNN end-to-end detection**: SNN detectors (SpikFormer, SEW-ResNet) trail ANN detectors by 5–15% on ImageNet/COCO. We need ANN backend for accuracy.
- **Using Poisson encoding on sRGB**: sRGB has already lost the linear radiometric relationship — photon count mapping is only valid on RAW data.

### Smallest adequate intervention
Replace the ISP (or learnable ISP module) with a lightweight SNN frontend (~3–5 LIF layers) that:
1. Encodes RAW photon counts to spikes via physically-grounded Poisson rate coding
2. Performs center-surround filtering (biological lateral inhibition) for noise/edge processing
3. Accumulates multi-frame information via LIF membrane dynamics (replaces explicit denoising)
4. Outputs spike rate maps as feature channels to a standard ANN detector

The SNN frontend is trained jointly with the ANN backend using surrogate gradient (SG) learning, with the ANN backend initialized from sRGB pretrained weights.

## Method Thesis
- **One-sentence thesis**: A spiking neural network frontend, grounded in the physical homology between RAW photon counts and biological spike generation, can replace the ISP pipeline for object detection while achieving competitive accuracy at 10× lower theoretical energy.
- **Why this is the smallest adequate intervention**: We replace ONE component (ISP/preprocessor) with ONE new mechanism (photon-to-spike SNN), keeping the detector frozen. The SNN is 3–5 layers — smaller than Dark-ISP (0.136 MB) or RAW-Adapter (0.2–0.8M params).
- **Why this route is timely**: Neuromorphic hardware (Speck, Loihi 2, Northpole) has reached deployment maturity. SNN training frameworks (SpikingJelly, snnTorch) are now stable. RAW domain perception has been validated across 43 papers. The intersection is ripe.

## Contribution Focus
- **Dominant contribution**: A physically-grounded photon-to-spike encoding scheme that maps RAW photon counts to LIF neuron firing rates, establishing that Poisson noise in RAW data is the natural physical basis for stochastic spike generation (not a nuisance to suppress).
- **Supporting contribution**: A hybrid SNN-ANN architecture where a lightweight SNN frontend (center-surround + LIF accumulation) replaces the ISP, outputting feature maps to a pretrained ANN detector trained via surrogate gradients.
- **Explicit non-contributions**: (1) Not a new SNN neuron model or training algorithm. (2) Not a new ANN detector. (3) Not a neuromorphic hardware implementation. (4) Not an event-camera method.

## Proposed Method

### Complexity Budget
- **Frozen / reused**: ANN detector backbone (ResNet-50 or Swin-T from sRGB pretrained weights). COCO/ImageNet pretrained detector head.
- **New trainable components**: (1) Photon-to-Spike encoder (no learnable params — physics-based). (2) SNN frontend: 3–5 LIF layers with center-surround convolution (≈0.01–0.05M params). Total new params: ≤0.05M.
- **Tempting additions intentionally excluded**: (1) STDP online adaptation (defer to future work — adds training complexity). (2) Color opponency channels (can be absorbed by SNN conv weights). (3) Predictive coding frame-differencing (defer — single-frame first). (4) Attention mechanisms (unnecessary for a 3-layer SNN).

### System Overview

```
CMOS RAW (Bayer RGGB, 12-14 bit)
    │
    ▼
[1. Photon-to-Spike Encoder]  (no learnable params)
    │  RAW value x → λ = f(x, gain, exposure)
    │  Sample spike train s ~ Poisson(λ·Δt) for T steps
    │  OR: deterministic rate coding s[t] = 1 iff x/2^n > threshold_t
    │  Output: spike tensor S ∈ {0,1}^{H×W×C×T}  (C=4 Bayer channels)
    │
    ▼
[2. Center-Surround SNN Layer]  (lateral inhibition)
    │  DoG-like convolution on spike counts
    │  LIF: V[t] = λ_decay·V[t-1] + W*S[t]; if V>θ: fire, reset
    │  Output: edge-enhanced spike feature map
    │  ≈1 conv layer (3×3, 4→32 channels)
    │
    ▼
[3. LIF Feature Accumulation Layers]  (multi-scale + denoising)
    │  2-3 SEW-ResNet blocks (spiking residual)
    │  LIF accumulation naturally averages over T steps → denoising
    │  Output: spike rate map R ∈ R^{H'×W'×K}  (K=64-128 feature channels)
    │  (rate = spike_count / T, computed at readout)
    │
    ▼
[4. Rate-to-ANN Bridge]  (spike rate → ANN input)
    │  R = spike_count / T  (simple normalization)
    │  Optional: 1×1 conv to align channel count with ANN expected input
    │  Output: feature tensor F ∈ R^{H'×W'×K}
    │
    ▼
[5. ANN Detector]  (frozen or LoRA-tuned)
    │  ResNet-50 / Swin-T backbone (from COCO/ImageNet pretrained)
    │  + FPN + detection head (YOLOv3/DETR/Mask R-CNN style)
    │  Output: detection results
    │
    ▼
Detection Results (boxes, scores, classes)
```

### Core Mechanism: Photon-to-Spike Encoding

**Input**: RAW Bayer image `X ∈ N^{H×W×4}` (RGGB packed, 12-14 bit integers representing photon counts).

**Physics**: Each pixel value `x` is a sample from Poisson(λ) where `λ = L·t_exp·QE·g_iso` (L = scene radiance, t_exp = exposure time, QE = quantum efficiency, g_iso = analog gain). The Poisson variance equals the mean: `σ² = λ`. In low light, λ is small → high relative noise (SNR = √λ).

**Encoding** (no learnable parameters):
1. **Black level subtraction**: `x' = x - black_level` (per-channel, from EXIF metadata)
2. **Gain normalization**: `x'' = x' / gain` (convert to photon count estimate)
3. **Poisson rate mapping**: `λ_i = x''_i / 2^bit_depth` (normalize to [0,1] firing probability)
4. **Spike generation**: For each time step `t ∈ {1,...,T}`:
   - **Stochastic mode**: `s[t] ~ Bernoulli(λ_i)` — physically faithful, samples from the same Poisson distribution that generated the RAW data
   - **Deterministic mode (for GPU training)**: `s[t] = 1` if `λ_i > (T-t)/T` else `0` — rate coding with T steps, deterministic gradient

**Key insight**: In stochastic mode, the Poisson noise in RAW data IS the spike generation noise. We are not adding noise — we are interpreting the existing photon count uncertainty as spike timing uncertainty. Multi-step LIF accumulation over T steps recovers the rate (signal) from noisy spikes (noise), achieving the same effect as multi-frame averaging but within a single exposure's time window.

**Output**: Spike tensor `S ∈ {0,1}^{H×W×4×T}` (4 Bayer channels, T time steps).

**Why this is the main novelty**: No prior work has established the physical mapping from RAW photon counts to SNN spikes. Existing SNN vision works use arbitrary encoding (direct, rate, latency) on RGB/preprocessed images. Existing RAW works use perceptual encoding (μ-law, PQ, PU21) heuristics. Our encoding is derived from physics: the same Poisson process that generates photons generates our spikes.

### Center-Surround SNN Layer (Lateral Inhibition)

**Purpose**: Replace ISP denoising + edge enhancement with a single bio-inspired operation.

**Mechanism**: DoG-like convolution implemented as LIF neurons with excitatory center and inhibitory surround:
- Center kernel: `[0, 1, 0; 1, 4, 1; 0, 1, 0]` (excitatory)
- Surround kernel: `[1, 0, 1; 0, -4, 0; 1, 0, 1]` (inhibitory)
- Combined: standard 3×3 convolution with DoG weights, followed by LIF dynamics

**LIF dynamics**:
```
V[t] = λ_decay · V[t-1] + Σ(W · S[t])  - θ_inhibit · neighbor_activity
if V[t] > θ_fire:
    spike[t] = 1
    V[t] = 0  (reset)
else:
    spike[t] = 0
```

**Why this works for RAW**:
- Uniform regions (sky, walls): center ≈ surround → V stays low → no spike → natural noise suppression
- Edge regions: center ≠ surround → V exceeds threshold → spike → edge signal preserved
- Random noise: uncorrelated → center-surround cancels → no systematic firing

**Learnable component**: The DoG weights are initialized from biological receptive field models but made learnable (fine-tuned via surrogate gradients). 3×3 conv, 4→32 channels = 32×4×9 = 1,152 params.

### LIF Feature Accumulation Layers

**Purpose**: Multi-scale feature extraction with built-in temporal denoising.

**Architecture**: 2–3 Spiking Element-wise ResNet (SEW-ResNet) blocks:
- Each block: Conv(3×3) → LIF → Conv(3×3) → LIF → residual add
- Channel progression: 32 → 64 → 128
- Spatial downsampling: stride-2 conv at each block

**Temporal denoising via LIF**:
- Over T time steps, LIF membrane potential `V[t] = Σ_{τ≤t} λ_decay^{t-τ} · input[τ]` accumulates consistent signal while random noise averages out
- Signal SNR improves as √T (same as multi-frame averaging, but within a single RAW frame's encoding window)
- At readout: `R = Σ_t spike[t] / T` gives the spike rate = denoised feature

**Param count**: 3 SEW-ResNet blocks ≈ 0.03–0.05M params (comparable to SFAE's 0.04M).

### Rate-to-ANN Bridge

**Purpose**: Convert SNN spike rates to ANN-compatible feature maps.

**Mechanism**: Simple spike count normalization:
```
R = (Σ_{t=1}^{T} spike[t]) / T  ∈ [0, 1]
F = BatchNorm(R)  (optional: 1×1 conv for channel alignment)
```

**ANN compatibility**: The spike rate R ∈ [0,1] has similar statistics to normalized RGB images (after standard preprocessing). The BatchNorm layer calibrates the distribution to match the pretrained ANN's expected input statistics (mean/std from ImageNet normalization).

**Transfer learning**: The ANN detector is initialized from COCO-pretrained weights. During joint training:
- SNN frontend: trained with surrogate gradient (ATan or Sigmoid surrogate)
- ANN detector: frozen backbone + LoRA-tuned (rank=8) or full fine-tuning of detection head

### Training Recipe

**Stage 1: SNN frontend warm-up (5 epochs)**
- Freeze ANN detector
- Train SNN frontend with a feature alignment loss: L1(SNN_features, ISP_features) where ISP_features are from a pre-trained Dark-ISP or GenISP model
- This bootstraps the SNN to produce ISP-like features

**Stage 2: Joint end-to-end training (50 epochs)**
- Unfreeze detection head (or LoRA)
- SNN trained with surrogate gradient (ATan: g(x) = 1/(π(1+x²)) for |x|<1, else 0)
- Detection loss: standard (focal loss for classification + GIoU for regression)
- Optimizer: AdamW, lr=1e-4 (SNN), lr=1e-5 (ANN LoRA)
- T=4 time steps (balance between temporal resolution and compute)

**Stage 3: Optional energy optimization**
- Spike pruning: reduce T for static scenes (adaptive time steps)
- Quantization: SNN weights to INT8

**Data**: LOD dataset (2,230 images, Canon EOS 5D Mark IV, 8 classes, low-light + normal). PASCALRAW (4,259 images, Nikon D3200, 3 conditions).

### Inference Path

```
RAW input → Photon-to-Spike (T=4 steps) → Center-Surround SNN → SEW-ResNet blocks
  → Spike rate readout → BatchNorm → ANN Detector → Detection output
```

- Total latency (GPU): SNN frontend ~2ms (T=4 steps, 3 layers) + ANN detector ~15ms = ~17ms
- Total latency (neuromorphic hardware, projected): SNN frontend ~0.2ms + ANN detector ~15ms = ~15.2ms
- Comparison: Dark-ISP + ResNet-50 = ~18ms total (ISP ~3ms + detector ~15ms)

### Failure Modes and Diagnostics

1. **SNN training instability (surrogate gradient vanishing/explosion)**:
   - Detect: monitor gradient norm at each layer; check if LIF membrane potentials saturate
   - Mitigate: gradient clipping, threshold adaptation, use Sigmoid surrogate instead of ATan
   - Fallback: train SNN with ANN-to-SNN conversion (channel-wise normalization)

2. **Feature distribution mismatch (SNN features ≠ ISP features distribution)**:
   - Detect: compare feature statistics (mean, std, activation sparsity) between SNN and ISP
   - Mitigate: stronger BatchNorm alignment, add feature distillation loss from Dark-ISP teacher
   - Diagnostic: t-SNE visualization of SNN vs ISP features

3. **Low-light failure (insufficient photons → no spikes)**:
   - Detect: measure spike firing rate per image; if <5% neurons fire, signal degradation
   - Mitigate: adaptive threshold lowering for dark images; increase T for dark scenes
   - This is where the physical encoding shines: dark images have low λ → sparse firing → LIF accumulation over more steps recovers signal

4. **Bayer CFA artifacts (channel imbalance)**:
   - Detect: compare per-channel firing rates; G channel fires 2× more than R/B
   - Mitigation: per-channel threshold calibration (automatic, from training data statistics)

### Novelty and Elegance Argument

**Closest work**:
- *Dark-ISP* [Guo 2025]: Replaces ISP with learnable linear+nonlinear ANN modules. We replace ISP with SNN — different compute paradigm, different physical grounding.
- *FreqAdapt* [Li 2026]: Maps ISP operations to Fourier domain. We map ISP operations to neuromorphic (spike) domain — orthogonal and potentially complementary.
- *U-Net SNN* [Li 2025]: SNN for image dehazing. Demonstrates SNN can do image restoration, but uses RGB input (not RAW), no physical encoding.
- *EeveeDark* [Eker 2026]: BNN + Event + RAW for low-light enhancement. Closest in spirit (brain-inspired + RAW), but uses BNN (not SNN) and events (not CMOS only), and does enhancement (not detection).
- *SpikingBrain2.0* [2026]: Large-scale SNN with INT8 spike encoding path. Shows SNN can scale, but not applied to RAW/sensor data.

**Exact difference**: We are the first to:
1. Establish the physical mapping from RAW photon counts (Poisson) to SNN spike trains (Bernoulli/Poisson firing)
2. Use SNN as an ISP replacement for downstream ANN detection
3. Exploit LIF temporal accumulation as physically-grounded single-frame denoising

**Why this is focused**: One encoding scheme (photon-to-spike) + one architecture (SNN frontend + ANN backend) + one key claim (competitive accuracy at lower energy). No attention modules, no multi-modal fusion, no event cameras, no hardware co-design. The elegance comes from the physical depth of the core insight: noise is not an enemy, it is the spike generation mechanism.

## Claim-Driven Validation Sketch

### Claim 1 (Main): Photon-to-Spike SNN frontend achieves competitive detection accuracy vs ANN ISP methods, at lower theoretical energy
- **Minimal experiment**: Object detection on LOD dataset (low-light + normal)
- **Baselines**: (a) Dark-ISP + ResNet-50 (70.4 mAP), (b) RAW-Adapter + ResNet-50 (62.2 mAP), (c) SFAE (39.7 mAP), (d) Direct RAW + ResNet-50 (no ISP, 49.1 mAP), (e) SID + ResNet-50 (49.1 mAP)
- **Ablations**:
  - Encoding: Poisson stochastic vs deterministic rate vs direct (pixel→V_mem) vs μ-law+ANN
  - Time steps: T=1, 2, 4, 8, 16
  - SNN depth: 1, 2, 3, 5 layers
  - Center-surround: with vs without (plain conv)
  - LIF accumulation: single-step (T=1) vs multi-step (T=4)
- **Metric**: mAP on LOD (primary), theoretical operations count (secondary)
- **Expected evidence**: mAP within 95% of Dark-ISP (≥66.9 mAP), with ≥10× fewer MAC operations

### Claim 2 (Supporting): Poisson noise in RAW data serves as the physical basis for spike generation, and LIF accumulation provides principled denoising
- **Minimal experiment**: Low-light subset of LOD (only dark condition images)
- **Baselines**: (a) SNN with μ-law encoding (no physical mapping), (b) SNN with direct encoding (pixel→V_mem), (c) SNN with Poisson encoding but T=1 (no accumulation)
- **Metric**: mAP on LOD-dark subset, spike firing rate analysis, SNR improvement vs T
- **Expected evidence**: Poisson encoding + T=4 outperforms μ-law encoding by ≥2 mAP on dark subset; SNR improves as √T (validate empirically)

## Experiment Handoff Inputs
- **Must-prove claims**: (1) SNN frontend ≥95% of Dark-ISP mAP on LOD. (2) Poisson encoding > μ-law encoding on low-light subset.
- **Must-run ablations**: Encoding scheme × Time steps × SNN depth × Center-surround on/off
- **Critical datasets / metrics**: LOD (mAP), PASCALRAW (mAP, cross-sensor), LOD-dark subset (mAP, SNR)
- **Highest-risk assumptions**: (1) Surrogate gradient training converges for 3-layer SNN with detection loss. (2) SNN features are compatible with pretrained ANN (distribution alignment via BatchNorm sufficient). (3) T=4 time steps provide sufficient temporal resolution.

## Compute & Timeline Estimate
- **Estimated GPU-hours**: 200–400 GPU-hours (LOD: 2,230 images, 4 encoding schemes × 5 T values × 3 depths = 60 configs, each ~5 GPU-hours; joint training ~3 GPU-hours per config)
- **Data / annotation cost**: Zero (LOD and PASCALRAW are publicly available with annotations)
- **Timeline**: Month 1: SNN frontend implementation + encoding validation. Month 2: Joint training + LOD experiments. Month 3: PASCALRAW + ablations + energy analysis. Month 4: Paper writing.
