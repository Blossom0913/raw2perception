# Experiment Tracker

**Project**: Photon-to-Spike: Brain-Inspired RAW Image Perception
**Date**: 2026-08-17
**Source Plan**: `refine-logs/EXPERIMENT_PLAN.md`

## Run Registry

| Run ID | Milestone | Purpose | System / Variant | Split | Metrics | Priority | Status | Notes |
|--------|-----------|---------|-------------------|-------|---------|----------|--------|-------|
| **M0: Sanity** |
| R001 | M0 | Data pipeline: LOD RAW loading + Bayer packing | N/A | LOD | Visual check, shape assert | MUST | TODO | Verify RGGB packed format, black level extraction |
| R002 | M0 | Data pipeline: Unprocessing synthetic RAW | N/A | ImageNet→synthetic RAW | Visual check, value range | MUST | TODO | Brooks 2019 unprocessing, 10× expansion |
| R003 | M0 | Overfit one batch (sanity) | SNN frontend + linear cls | 1 batch LOD | Loss → near 0 | MUST | TODO | If can't overfit 1 batch, architecture bug |
| **M1: Phase 0 Pilot (SG Convergence Gate)** |
| R004 | M1 | Phase 0 pilot, seed 0 | SNN (Poisson T=4, SEW-ResNet, adaptive LIF) → linear 128→8 | LOD 80/10/10 | Top-1 acc, loss curve, grad norm, firing rate | MUST | TODO | 10 epochs, AdamW 1e-4, ATan α=2 |
| R005 | M1 | Phase 0 pilot, seed 1 | Same as R004 | Same | Same | MUST | TODO | Seed variation |
| R006 | M1 | Phase 0 pilot, seed 2 | Same as R004 | Same | Same | MUST | TODO | Seed variation |
| R006b | M1 | Phase 0 control (no SNN) | μ-law → linear 128→8 (ANN) | LOD | Top-1 acc | MUST | TODO | Upper bound for linear separability |
| **GATE: If R004-R006 acc < 60% or grad vanishes → invoke failure decision tree before proceeding** |
| **M2: Baseline Reproduction** |
| R007 | M2 | Reproduce Dark-ISP+R50 on LOD, seed 0 | Dark-ISP (0.136MB) + R50 | LOD standard split | mAP@0.5, mAP@[.5:.95] | MUST | TODO | Target: mAP ≥ 68 (reported 70.4) |
| R008 | M2 | Reproduce Dark-ISP+R50, seed 1 | Same | Same | Same | MUST | TODO | Second seed for variance |
| **M3: Main Method** |
| R009 | M3 | Full method on LOD, seed 0 | Config 1: Poisson T=4 + SEW-ResNet + DoG + adaptive LIF → R50 frozen+LoRA | LOD standard | mAP@0.5, mAP@[.5:.95], AC ops, params | MUST | TODO | 60 epochs (Phase A: 1-10, Phase B: 11-60) |
| R010 | M3 | Full method, seed 1 | Same | Same | Same | MUST | TODO | |
| R011 | M3 | Full method, seed 2 | Same | Same | Same | MUST | TODO | |
| **M4: Ablation Sweep** |
| **Encoding Isolation (MUST-RUN)** |
| R012 | M4 | Config 2: μ-law ANN control, seed 0 | μ-law → R50 (no SNN) | LOD | mAP@0.5, params | MUST | TODO | ANN upper bound without SNN |
| R013 | M4 | Config 3: Poisson T=1, seed 0 | Poisson T=1 + SEW-ResNet + DoG + adaptive LIF | LOD | mAP, firing rate, feature SNR | MUST | TODO | No temporal denoising |
| R014 | M4 | Config 5: Direct pixel→V_mem, seed 0 | Direct T=4 + SEW-ResNet + DoG + adaptive LIF | LOD | mAP, firing rate, feature SNR | MUST | TODO | No physical encoding |
| R015 | M4 | Config 8: Fixed LIF, seed 0 | Poisson T=4 + SEW-ResNet + DoG + fixed τ=0.25, θ=0.5 | LOD | mAP, params | MUST | TODO | No learnable τ/θ |
| R016 | M4 | Config 3, seed 1 | Same as R013 | Same | Same | MUST | TODO | |
| R017 | M4 | Config 5, seed 1 | Same as R014 | Same | Same | MUST | TODO | |
| **Extended Ablation (NICE-TO-HAVE, 1 seed if budget allows)** |
| R018 | M4 | Config 4: Poisson T=8, seed 0 | Poisson T=8 + SEW-ResNet + DoG + adaptive LIF | LOD | mAP, firing rate, SNR √T trend | NICE | TODO | More denoising |
| R019 | M4 | Config 6: SpikFormer, seed 0 | Poisson T=4 + SpikFormer blocks | LOD | mAP, params | NICE | TODO | Attention-based SNN |
| R020 | M4 | Config 7: Plain conv (no DoG), seed 0 | Poisson T=4 + SEW-ResNet + plain conv init | LOD | mAP | NICE | TODO | Center-surround ablation |
| **M5: PASCALRAW + Energy + Qualitative** |
| R021 | M5 | PASCALRAW, Config 1, seed 0 | Full method | PASCALRAW train/test | mAP per condition (indoor/low-light/outdoor) | NICE | TODO | Cross-sensor generalization |
| R022 | M5 | PASCALRAW, Dark-ISP+R50, seed 0 | Dark-ISP baseline | PASCALRAW | Same | NICE | TODO | Baseline for comparison |
| R023 | M5 | PASCALRAW, μ-law+R50, seed 0 | μ-law baseline | PASCALRAW | Same | NICE | TODO | Simple encoding baseline |
| R024 | M5 | Energy analysis (analytical) | All methods | N/A | MAC/AC ops per layer, theoretical energy (45nm) | MUST | TODO | No GPU cost — computed from architecture spec |
| R025 | M5 | Qualitative: spike visualization | Config 1 (trained) | 10 LOD images | Spike patterns, firing heatmaps, DoG receptive fields | NICE | TODO | Forward pass only, <1 GPU-h |
| R026 | M5 | Qualitative: reconstruction quality | Config 1 (trained, decoder) | 10 LOD images | PSNR(decode(R), X_norm) | NICE | TODO | Decoder output visualization |
| R027 | M5 | Firing rate vs illumination analysis | Config 1 (trained) | LOD-dark + LOD-normal | Firing rate distribution, rate vs pixel intensity | NICE | TODO | Scatter plot + histogram |

## Summary Statistics

| Category | Count | GPU-hours (est.) | Status |
|----------|-------|------------------|--------|
| MUST-RUN | 16 runs | ~515 | All TODO |
| NICE-TO-HAVE | 11 runs | ~216 | All TODO |
| **Total** | **27 runs** | **~731** | |

## Gate Summary

| Gate | Condition | Consequence if failed |
|------|-----------|----------------------|
| M0→M1 | Data pipeline works, 1 batch overfits | Fix data loader / architecture bug |
| M1→M2 | Phase 0: acc ≥ 60%, grad > 0, firing ∈ [5%, 80%] | Invoke failure decision tree (lr→surrogate→arch→ANN-to-SNN fallback) |
| M2→M3 | Dark-ISP mAP ≥ 68 (within 2.4 of 70.4) | Debug baseline reproduction; if can't match, cite original numbers |
| M3→M4 | Main method mAP ≥ 63 (minimum acceptable) | Investigate feature mismatch; strengthen calibration |
| M4→M5 | Core ablations show encoding effect (C1 > C5 by ≥2 mAP) | If no encoding effect, reframe paper around architecture |

---

## Per-Run Detail (Key Runs Only)

### R004-R006: Phase 0 Pilot (SG Convergence Gate)

**Command** (conceptual):
```bash
python train_pilot.py \
  --dataset LOD \
  --encoding poisson_bernoulli \
  --T 4 \
  --surrogate atan --alpha 2.0 \
  --lif_tau 0.25 --lif_theta 0.5 \
  --theta_warmup 0.3 0.5 3 \
  --epochs 10 --batch_size 64 \
  --optimizer AdamW --lr 1e-4 --wd 0.05 --grad_clip 1.0 \
  --schedule cosine \
  --augment gain_scaling black_level_jitter crop flip \
  --seed {0,1,2} \
  --output runs/phase0_pilot_seed{seed}
```

**Monitoring checklist** (per epoch):
- [ ] Training loss decreasing (allowing noise)
- [ ] Validation loss not diverging from training loss (gap < 15%)
- [ ] Gradient norm > 0 for all layers (check: center-surround conv, SEW-ResNet block 1 & 2, LIF params)
- [ ] Firing rate per layer: center-surround ∈ [10%, 70%], SEW-ResNet-1 ∈ [5%, 60%], SEW-ResNet-2 ∈ [5%, 50%]
- [ ] Membrane potential saturation rate < 30% (V > 2θ for most neurons = saturated)
- [ ] τ and θ are changing (not stuck at init values)

### R009-R011: Main Method (Full Detection Training)

**Training curriculum**:
```
Phase A (epochs 1-10):  L = 0.3 × L_det + 0.7 × L_recon
Phase B (epochs 11-60): L = 1.0 × L_det + 0.1 × L_recon (cosine decay to 0 by epoch 30)
```

**Monitoring checklist**:
- [ ] Phase A: reconstruction loss decreasing (RAW features are meaningful)
- [ ] Phase A: detection mAP rising (joint training doesn't hurt detection)
- [ ] Phase B (epoch 30+): reconstruction loss weight → 0, detection mAP should still rise
- [ ] Final mAP ≥ 66.9 (95% of Dark-ISP)
- [ ] If mAP < 63: check KL divergence between SNN rate output and R50 expected input distribution
