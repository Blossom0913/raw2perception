# Round 1 Review (Self-Review — Friday GLM unavailable)

> Friday GLM review MCP returned HTTP 401: "当前 App ID 已被禁用".
> Performing rigorous self-review following the same framework.

## Scoring

### 1. Problem Fidelity: 8/10
The method still attacks the original bottleneck (ISP replacement with lower energy). The physical homology (Poisson photon counts → spike generation) is a genuinely novel angle. However, there is a subtle tension: the success condition requires "≥95% of Dark-ISP mAP" AND "≥10× fewer operations" — but the SNN runs on GPU during validation (not neuromorphic hardware), so the "10× fewer operations" claim is theoretical and may not translate to actual wall-clock speedup on GPU. This could weaken the practical impact argument.

**Weakness**: The energy advantage is only theoretical when validated on GPU. A reviewer might ask "if you only run on GPU, what's the point of SNN?"
**Fix**: Reframe — the contribution is the *encoding principle* and *architecture*, with energy analysis as supporting evidence (theoretical ops count + neuromorphic hardware projection). Explicitly state that GPU validation is for method verification, and the energy benefit materializes on neuromorphic hardware (Speck/Loihi). Add an "operations count" analysis (MAC vs AC operations) as a proxy metric.
**Priority**: IMPORTANT

### 2. Method Specificity: 7/10
The encoding is well-specified (black level, gain normalization, Poisson rate mapping, spike generation). The LIF dynamics and center-surround mechanism are concrete. However, several critical implementation details are missing:

**Weaknesses**:
(a) The "deterministic mode" encoding `s[t] = 1 if λ_i > (T-t)/T else 0` is unclear — this produces a fixed pattern where all pixels with λ > 0.75 fire at t=1, λ > 0.5 fire at t=2, etc. This is essentially a threshold-based rate code, not a Poisson process. The relationship between this and the "stochastic mode" is not well justified.
(b) The transition from 4 Bayer channels to ANN input is unclear — does the SNN output 4-channel feature maps? The ANN expects 3-channel RGB. The "1×1 conv for channel alignment" is mentioned but not specified (what channel count? 3? 64?).
(c) The Stage 1 "feature alignment loss" against Dark-ISP features assumes Dark-ISP is available as a teacher — but Dark-ISP processes Bayer to RGB, while SNN outputs spike rates. The feature spaces are different.
(d) No specification of how surrogate gradient flows through the Poisson sampling step (non-differentiable).

**Fixes**:
(a) Simplify: use **rate coding** as primary — `s[t] ~ Bernoulli(λ_i)` for T steps, with straight-through estimator (STE) for gradient. Drop the "deterministic mode" — it's unnecessary complexity. The stochastic mode IS the physics-based mode.
(b) Specify: SNN outputs K=64 or 128 channel feature maps (not 4). The channel progression 4→32→64→128 is clearly stated in SEW-ResNet blocks. The ANN receives 128-channel features as input to its first conv layer (replace the first conv of ResNet-50 to accept 128 channels instead of 3).
(c) Replace Stage 1 with: train SNN frontend with a **reconstruction loss** — decode SNN features to RGB via a lightweight decoder (trained jointly, discarded at inference). This is cleaner than distilling from Dark-ISP.
(d) Use straight-through estimator (STE): ∂s/∂λ = 1 (gradient passes through Bernoulli sampling as if it were identity). Standard in SpikingJelly.
**Priority**: CRITICAL (a, c, d), IMPORTANT (b)

### 3. Contribution Quality: 8/10
The dominant contribution (photon-to-spike physical encoding) is genuinely novel and well-scoped. The supporting contribution (hybrid SNN-ANN architecture) is appropriate and doesn't sprawl. The exclusion list (no STDP, no event cameras, no hardware co-design) is good.

**Weakness**: The "LIF temporal denoising" claim needs more rigorous treatment. The claim that "SNR improves as √T" assumes independent noise across time steps, but the Poisson encoding of a single RAW frame produces correlated spikes (same λ for all T steps). True √T improvement requires either (a) multiple independent RAW frames, or (b) stochastic sampling that decorrelates — but the independence assumption needs to be stated explicitly.
**Fix**: Clarify that the √T denoising applies to **stochastic Poisson sampling** (Bernoulli trials are i.i.d. given λ), which provides independent noise realizations across T steps. For deterministic rate coding, there is no denoising benefit from multiple T steps (all steps produce the same pattern). This actually strengthens the case for stochastic encoding.
**Priority**: IMPORTANT

### 4. Frontier Leverage: 6/10
**Weakness**: The proposal uses SEW-ResNet and LIF — these are well-established SNN components from 2021. The surrogate gradient (ATan) is also standard. The proposal doesn't leverage any recent (2024-2026) SNN advances like:
- SpikFormer (SNN Transformer, ICCV 2023) — could provide better feature extraction than SEW-ResNet
- SpikingBrain2.0's dual-path (INT8 spike + FP8 quantization) — could inform the SNN-ANN bridge
- Learnable membrane time constant (MTL-LIF, 2024) — could improve adaptation
- The "Rate-to-ANN Bridge" (BatchNorm + 1×1 conv) is very simplistic — a more principled bridge could use a learnable normalization layer or feature distillation

**Fix**:
(a) Replace SEW-ResNet with **Spiking Transformer (SpikFormer)** blocks — this is more modern and provides better feature representation. Or at minimum, offer it as an ablation option.
(b) Replace the simple BatchNorm bridge with a **learnable feature calibration layer** (1-layer MLP or depthwise conv + BN + GELU) — this is still lightweight but more principled than just BN.
(c) Consider **learnable LIF parameters** (membrane time constant, threshold) as part of the SNN frontend — this is a 2024+ improvement that makes the SNN adaptive.
**Priority**: IMPORTANT

### 5. Feasibility: 7/10
**Weaknesses**:
(a) LOD dataset has only 2,230 images — very small for training an SNN from scratch. Even with pretrained ANN, the SNN frontend needs enough data to learn meaningful features. Data augmentation is not mentioned.
(b) The surrogate gradient training of SNN through detection loss is the highest-risk assumption. SNN training with SG is known to be unstable for deep networks (>5 layers). While 3 layers is feasible, the detection loss (focal + GIoU) is complex and may not provide clean gradients through the LIF nonlinearity.
(c) The 60-config ablation grid (4 encodings × 5 T × 3 depths) is too large for 200-400 GPU-hours. Each config on LOD (2,230 images) with ResNet-50 should take ~1-2 GPU-hours per epoch × 50 epochs = 50-100 GPU-hours. 60 configs × 50 GPU-hours = 3,000 GPU-hours, not 200-400.

**Fixes**:
(a) Add data augmentation: random crop, flip, brightness jitter (in RAW domain — multiply photon counts by random factor). Use synthetic RAW augmentation (Unprocessing) to expand training data.
(b) Reduce ablation grid: 3 encodings × 3 T values × 2 depths = 18 configs. Use warm-start from best config for fine-grained ablations. Total: ~18 × 50 = 900 GPU-hours. Still high — reduce to 2 encodings × 2 T × 2 depths = 8 primary configs.
(c) Fix GPU-hour estimate: 8 configs × ~50 GPU-hours + 50 GPU-hours for main training + 50 for PASCALRAW = ~500 GPU-hours. Update the estimate.
**Priority**: CRITICAL (b, c), IMPORTANT (a)

### 6. Validation Focus: 7/10
The two claims are well-matched to experiments. However:

**Weakness**: Claim 1's success bar ("≥95% of Dark-ISP mAP") is somewhat arbitrary and could be seen as setting a low bar. If the SNN achieves 66.9 mAP (95% of 70.4), a reviewer might ask "why not just use Dark-ISP?" The energy argument needs to be more compelling.
**Fix**: Add an explicit energy measurement: count the number of multiply-accumulate (MAC) operations for the SNN frontend vs Dark-ISP, and convert to theoretical energy (1 MAC ≈ 4.6pJ on 45nm, 1 AC operation on neuromorphic ≈ 0.1pJ). Present as a table: {Method, mAP, Params, MACs, Theoretical Energy}.
**Priority**: IMPORTANT

### 7. Venue Readiness: 7/10
**Weakness**: The novelty is strong (physical photon-to-spike mapping), but the execution feels somewhat conservative — 3-layer SEW-ResNet + BatchNorm bridge is not technically exciting. A top venue (CVPR/NeurIPS) would want either (a) a deeper SNN architecture that shows SNN can match ANN, or (b) a more sophisticated encoding that goes beyond simple Bernoulli sampling.
**Fix**: Consider adding a **multi-scale temporal encoding** — different T values for different spatial scales (fine details need more temporal steps, coarse features need fewer). This adds novelty without much complexity.
**Priority**: MINOR

## Overall Score: 7.0/10

Weighted: PF 8×0.15 + MS 7×0.25 + CQ 8×0.25 + FL 6×0.15 + F 7×0.10 + VF 7×0.05 + VR 7×0.05
= 1.2 + 1.75 + 2.0 + 0.9 + 0.7 + 0.35 + 0.35 = 7.25

**Verdict: REVISE**

## Simplification Opportunities
1. **Drop the "deterministic mode" encoding** — it adds complexity without clear benefit. Use stochastic Bernoulli sampling as the only encoding, with STE for gradients.
2. **Drop the 3-stage training** — merge Stage 1 (warm-up) and Stage 2 (joint) into a single curriculum: first 10 epochs with reconstruction loss weight decreasing, detection loss weight increasing. One stage, two losses, curriculum schedule.
3. **Drop the color opponency discussion entirely** — already excluded but mentioned in complexity budget. Remove all references to keep the proposal clean.

## Modernization Opportunities
1. **Replace SEW-ResNet with SpikFormer blocks** — SNN Transformer is more modern (ICCV 2023) and provides better feature extraction. At minimum, include as an ablation.
2. **Use learnable LIF parameters** — membrane time constant and firing threshold as learnable parameters (differentiable LIF, 2024+). This is a small change (a few scalar parameters per layer) but significantly improves adaptability.
3. **Replace BatchNorm bridge with a lightweight calibration MLP** — 1-layer (128→128, GELU, BN) instead of just BN. More principled feature distribution alignment.

## Drift Warning
NONE — the method still solves the anchored problem (ISP replacement with SNN for energy efficiency).

## Action Items (Priority-ranked)
1. [CRITICAL] Fix encoding: drop deterministic mode, use stochastic Bernoulli + STE only
2. [CRITICAL] Fix SNN-ANN bridge: specify channel count (128→3 or 128→64→first_conv replacement)
3. [CRITICAL] Fix Stage 1 training: replace Dark-ISP distillation with reconstruction decoder
4. [CRITICAL] Fix GPU-hour estimate: 500-900 GPU-hours, not 200-400
5. [IMPORTANT] Clarify √T denoising: only for stochastic sampling (i.i.d. Bernoulli), not deterministic
6. [IMPORTANT] Add SpikFormer as ablation option
7. [IMPORTANT] Add learnable LIF parameters
8. [IMPORTANT] Add energy measurement table (MACs + theoretical energy)
9. [IMPORTANT] Add data augmentation for RAW domain
10. [MINOR] Consider multi-scale temporal encoding
11. [MINOR] Reduce ablation grid to 8 primary configs
