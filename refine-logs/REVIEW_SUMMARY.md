# Review Summary

**Problem**: Replace camera ISP with a brain-inspired SNN frontend that physically maps RAW photon counts to spikes, for energy-efficient object detection.
**Initial Approach**: Photon-to-Spike encoding + SNN frontend + ANN backend hybrid architecture.
**Date**: 2026-08-17
**Rounds**: 2 / 5 (stopped — remaining gap is experimental, not design)
**Final Score**: 7.85 / 10
**Final Verdict**: REVISE (ready for experiment planning — remaining gap is feasibility evidence, which requires actual experiments)

> Note: Friday GLM review MCP was unavailable (HTTP 401: App ID disabled). All reviews are rigorous self-reviews following the same 7-dimension framework.

## Problem Anchor
[Verbatim — preserved throughout all rounds]
Traditional ISP pipelines introduce latency, info loss, and power. RAW-domain methods replace ISP with ANN preprocessors on GPU. No method exploits the physical homology between RAW photon counts and biological spike generation.

## Round-by-Round Resolution Log

| Round | Main Reviewer Concerns | What This Round Simplified / Modernized | Solved? | Remaining Risk |
|-------|-------------------------|------------------------------------------|---------|----------------|
| 1 | (a) Deterministic encoding mode unclear (b) SNN-ANN bridge unspecified (c) Dark-ISP distillation mismatched (d) SEW-ResNet is 2021-era (e) GPU-hour estimate wrong (f) Energy claim theoretical | Dropped deterministic mode; specified bridge (128→64 conv + calibration); replaced distillation with reconstruction decoder; added learnable LIF + SpikFormer ablation; fixed GPU estimate to 500h; added energy analysis table | Yes (a,b,c,d,e,f) | SG convergence unproven |
| 2 | (a) Reconstruction decoder unspecified (b) No feasibility evidence for SG (c) Learnable LIF too minor as contribution | Specified decoder (2-layer transconv, L1 on RAW); added Phase 0 pilot; reframed LIF as "adaptive temporal dynamics" design choice | Yes (a,b,c) | Fundamental: no pretrained SNN backbone for RAW; no neuromorphic hardware |

## Overall Evolution
- **Encoding**: Simplified from dual-mode (stochastic + deterministic) to single stochastic Bernoulli + STE. Cleaner physics story.
- **Architecture**: Modernized from plain SEW-ResNet + BatchNorm to SEW-ResNet + learnable LIF + depthwise calibration + SpikFormer ablation.
- **Training**: Simplified from 3-stage (warm-up → joint → energy opt) to 2-phase curriculum (reconstruction+detection → detection) with Phase 0 pilot.
- **Energy**: Added quantitative analysis table (MAC vs AC ops, theoretical energy at 45nm).
- **Data**: Added RAW-domain augmentation + synthetic RAW expansion (Unprocessing).
- **Dominant contribution**: Sharpened from "physical encoding + bio-ISP + hybrid arch" (3 things) to "photon-to-spike encoding" (1 dominant) + "hybrid architecture" (1 supporting).

## Final Status
- **Anchor status**: Preserved — method still replaces ISP with physically-grounded SNN
- **Focus status**: Tight — one encoding, one architecture, one claim
- **Modernity status**: Appropriately frontier-aware (learnable LIF, SpikFormer ablation) while intentionally conservative (no unnecessary LLM/VLM/Diffusion bolt-ons)
- **Strongest parts**: Physical Poisson→Bernoulli mapping with √T denoising proof; energy analysis table; focused 8-config ablation
- **Remaining weaknesses**: (1) SG convergence for detection loss unproven (requires pilot experiment), (2) energy benefit only theoretical (no neuromorphic hardware), (3) small dataset (2,230 images, mitigated by augmentation)
