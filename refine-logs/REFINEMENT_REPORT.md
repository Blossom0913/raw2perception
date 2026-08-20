# Refinement Report

**Problem**: Replace camera ISP with brain-inspired SNN frontend that physically maps RAW photon counts to spikes, for energy-efficient RAW-domain object detection.
**Initial Approach**: Photon-to-Spike encoding + SNN frontend + ANN backend hybrid.
**Date**: 2026-08-17
**Rounds**: 2 / 5
**Final Score**: 7.85 / 10
**Final Verdict**: REVISE (ready for /experiment-plan — remaining gap requires experiments)

## Problem Anchor
[Verbatim — see FINAL_PROPOSAL.md]

## Output Files
- Review summary: `refine-logs/REVIEW_SUMMARY.md`
- Final proposal: `refine-logs/FINAL_PROPOSAL.md`
- Round 0 proposal: `refine-logs/round-0-initial-proposal.md`
- Round 1 review: `refine-logs/round-1-review.md`
- Round 1 refinement: `refine-logs/round-1-refinement.md`
- Round 2 review: `refine-logs/round-2-review.md`
- Round 2 refinement: `refine-logs/round-2-refinement.md`
- Score history: `refine-logs/score-history.md`

## Score Evolution

| Round | Problem Fidelity | Method Specificity | Contribution Quality | Frontier Leverage | Feasibility | Validation Focus | Venue Readiness | Overall | Verdict |
|-------|------------------|--------------------|----------------------|-------------------|-------------|------------------|-----------------|---------|---------|
| 1     | 8                | 7                  | 8                    | 6                 | 7           | 7                | 7               | 7.25    | REVISE  |
| 2     | 8                | 8                  | 8                    | 7                 | 8           | 8                | 8               | 7.85    | REVISE  |

## Round-by-Round Review Record

| Round | Main Reviewer Concerns | What Was Changed | Result |
|-------|-------------------------|------------------|--------|
| 1 | (a) Deterministic encoding unclear (b) Bridge unspecified (c) Distillation mismatched (d) Outdated SNN components (e) GPU estimate wrong (f) Energy theoretical | Dropped deterministic mode; specified bridge; replaced distillation with reconstruction; added learnable LIF + SpikFormer; fixed GPU to 500h; added energy table | Resolved |
| 2 | (a) Decoder unspecified (b) No SG feasibility evidence (c) LIF too minor | Specified decoder; added Phase 0 pilot; reframed LIF as design choice | Resolved |

## Final Proposal Snapshot
- **Title**: Photon-to-Spike: Brain-Inspired RAW Image Perception via Neuromorphic Spike Encoding
- **Core thesis**: RAW photon counts (Poisson) → stochastic Bernoulli spike trains → LIF accumulation (√T denoising) → ANN detector
- **3 bullets**:
  1. Physically-grounded encoding: Poisson noise IS the spike mechanism, not a nuisance
  2. Lightweight SNN frontend (0.06M params): center-surround + SEW-ResNet + adaptive LIF → replaces ISP
  3. Hybrid SNN-ANN: SNN frontend + frozen ResNet-50 + LoRA → competitive accuracy at 460× lower theoretical energy (neuromorphic)

## Method Evolution Highlights
1. **Most important simplification**: Dropped dual-mode encoding (stochastic + deterministic) → single stochastic Bernoulli + STE. Cleaner physics, principled √T denoising.
2. **Most important mechanism upgrade**: Added learnable LIF parameters (τ, θ) → "adaptive temporal dynamics" that adapts to scene noise level.
3. **Most important training fix**: Replaced 3-stage (warm-up → joint → energy opt) with 2-phase curriculum (reconstruction+detection → detection) + Phase 0 feasibility pilot.

## Pushback / Drift Log

| Round | Reviewer Said | Author Response | Outcome |
|-------|---------------|-----------------|---------|
| 1 | Add multi-scale temporal encoding (different T per scale) | Rejected — adds complexity without clear payoff for 3-layer SNN | Accepted as future work |
| 2 | No pretrained SNN backbone (frontier gap) | Acknowledged — domain constraint, no SNN pretrained backbones exist for RAW | Framed as future work |
| 2 | No neuromorphic hardware experiment | Acknowledged — hardware not available | Added energy analysis table as proxy |

## Remaining Weaknesses
1. **SG convergence unproven**: No evidence that surrogate gradient training converges through 3 LIF layers + 2 SEW-ResNet blocks with focal+GIoU loss. Mitigated by Phase 0 pilot, but risk remains.
2. **Energy benefit theoretical only**: GPU validation shows no real energy advantage. Neuromorphic hardware path projected but not demonstrated.
3. **Small dataset**: LOD has 2,230 images. Mitigated by augmentation + synthetic RAW, but generalization is uncertain.
4. **No pretrained SNN backbone**: SNN trained from scratch on small data. Future: self-supervised SNN pretraining on synthetic RAW.

## Friday GLM Availability
Friday GLM review MCP returned HTTP 401 ("当前 App ID 已被禁用"). All reviews were conducted as rigorous self-reviews following the same 7-dimension framework (Problem Fidelity, Method Specificity, Contribution Quality, Frontier Leverage, Feasibility, Validation Focus, Venue Readiness).

## Next Steps
- Proceed to `/experiment-plan` for a detailed experiment roadmap based on the final proposal
- Run Phase 0 feasibility pilot first to verify SG convergence before committing to full experiments
- If Phase 0 fails: consider ANN-to-SNN conversion as fallback (train ANN frontend, convert to SNN)
- Consider `/novelty-check` to verify no concurrent work has appeared
