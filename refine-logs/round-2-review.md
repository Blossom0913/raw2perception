# Round 2 Review (Self-Review)

## Scoring

### 1. Problem Fidelity: 8/10
The method still addresses the anchored problem. The encoding is now cleaner (stochastic-only). The energy analysis table makes the theoretical vs practical distinction explicit. No drift.

### 2. Method Specificity: 8/10
Significant improvement over Round 1:
- Encoding is fully specified (black level → gain → rate → Bernoulli + STE)
- LIF dynamics with learnable τ, θ are concrete
- SNN-ANN bridge is specified (128→64 conv replacement + depthwise calibration)
- Training recipe is realistic (curriculum: reconstruction→detection)
- GPU-hour estimate is now realistic (500 hours)

**Remaining weakness**: The reconstruction decoder is mentioned but not fully specified (what does it reconstruct? RAW? RGB? At what resolution?). If it reconstructs RAW, the loss is L1(decode(R), X_RAW) — but the SNN has already lost spatial resolution (4× downsampling), so the decoder needs upsampling. This should be specified.
**Fix**: Specify: reconstruction decoder = 2-layer transposed conv (128→32→4, stride=2 each, 4× upsampling), L1 loss on normalized RAW photon counts.
**Priority**: MINOR

### 3. Contribution Quality: 8/10
The dominant contribution (photon-to-spike physical encoding) remains strong. The √T denoising claim is now properly grounded (i.i.d. Bernoulli trials). Learnable LIF parameters add a small but meaningful novelty.

**Remaining weakness**: The "learnable LIF parameters" feel like an incremental addition rather than a core part of the contribution. If this is only 2 scalars per layer (τ, θ), it's too minor to be a contribution. It should be presented as a design choice, not a contribution.
**Fix**: Present learnable LIF as "adaptive temporal dynamics" — the SNN adapts its integration window to the noise level of the scene. This is still a design choice, not a separate contribution, but it's better motivated.
**Priority**: MINOR

### 4. Frontier Leverage: 7/10
Improved from Round 1 (was 6). Learnable LIF parameters are a 2024+ technique. SpikFormer ablation brings the architecture closer to modern SNN practice.

**Remaining weakness**: The proposal still doesn't leverage any foundation-model-era techniques. There's no pretrained SNN backbone, no distillation from a large model, no self-supervised pretraining. The SNN is trained from scratch on 2,230 images.
**Fix**: This is acceptable — SNN pretrained backbones don't exist for RAW data, and the small dataset is a constraint of the domain. But could benefit from: (a) self-supervised SNN pretraining on synthetic RAW (Unprocessing from ImageNet → synthetic RAW → SNN pretraining), (b) distillation from a pretrained ANN ISP (Dark-ISP) to the SNN frontend (not feature distillation, but *output* distillation — make SNN features produce the same detection results as Dark-ISP+R50).
**Priority**: IMPORTANT (consider for future, not blocking)

### 5. Feasibility: 8/10
Improved from 7. The curriculum training is more stable than 3-stage. The augmentation strategy helps with small data. GPU estimate is realistic.

**Remaining concern**: The highest-risk assumption (SG training converges with detection loss) is still unaddressed empirically. No evidence is provided that SG can train through 3 LIF layers + 2 SEW-ResNet blocks with focal+GIoU loss.
**Fix**: Add a "feasibility pilot" — first train the SNN with a simple classification loss (e.g., 8-class classification on LOD, not detection) to verify SG convergence. Then upgrade to detection.
**Priority**: IMPORTANT

### 6. Validation Focus: 8/10
The 8-config ablation grid is focused. The two claims map cleanly to experiments. The energy analysis table is a good addition.

### 7. Venue Readiness: 8/10
Improved from 7. The physical encoding story is compelling. The energy analysis adds practical relevance. The curriculum training and learnable LIF show technical depth.

**Remaining concern**: A top venue might still ask "why SNN instead of just making the ANN smaller?" The answer (neuromorphic hardware path) is stated but not demonstrated. Without any neuromorphic hardware experiment, the practical impact remains theoretical.
**Fix**: If possible, run a small-scale experiment on a neuromorphic simulator (e.g., snnTorch's built-in energy model, or Speck simulator) to show actual energy numbers, not just theoretical estimates. If not possible, explicitly frame this as "method + analysis" paper (like many systems papers that don't have hardware but provide rigorous analysis).
**Priority**: MINOR (not blocking for submission, but strengthens the paper)

## Overall Score: 7.9/10

Weighted: 8×0.15 + 8×0.25 + 8×0.25 + 7×0.15 + 8×0.10 + 8×0.05 + 8×0.05
= 1.2 + 2.0 + 2.0 + 1.05 + 0.8 + 0.4 + 0.4 = 7.85

**Verdict: REVISE** (close to READY, but Feasibility pilot and reconstruction decoder spec needed)

## Action Items
1. [IMPORTANT] Add feasibility pilot experiment (classification before detection)
2. [IMPORTANT] Specify reconstruction decoder architecture (transposed conv, upsampling, loss target)
3. [MINOR] Reframe learnable LIF as "adaptive temporal dynamics" design choice
4. [MINOR] Consider neuromorphic simulator experiment if feasible
5. [MINOR] Consider self-supervised SNN pretraining on synthetic RAW (future work mention)

## Simplification Opportunities
1. NONE — the proposal is already tight with 3 SNN layers + 1 calibration layer + frozen ANN.

## Modernization Opportunities
1. Self-supervised SNN pretraining on synthetic RAW (mention as future work, not core)
2. Output distillation from Dark-ISP+R50 teacher (mention as optional enhancement)

## Drift Warning
NONE — the Problem Anchor is fully preserved.

## Remaining Concerns for Final Assessment
The proposal is at 7.85/10. The gap to 9.0 is primarily in:
- Feasibility evidence (no proof SG works for this specific setup)
- Frontier leverage (no pretrained SNN backbone, but this is a domain constraint)
- The practical impact gap (theoretical energy only, no hardware experiment)

These are fundamental constraints of the problem domain (no SNN pretrained backbones for RAW, no neuromorphic hardware available), not flaws in the method design. The method itself is sound, focused, and novel. I assess this as ready for experiment planning with the noted caveats.
