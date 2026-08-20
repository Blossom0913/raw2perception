# Experiment Plan

**Problem**: Replace camera ISP with a brain-inspired SNN frontend that physically maps RAW photon counts to spikes, for energy-efficient RAW-domain object detection.
**Method Thesis**: RAW photon counts (Poisson) → stochastic Bernoulli spike trains → LIF accumulation (√T denoising) → frozen ANN detector, achieving competitive mAP at 460× lower theoretical energy on neuromorphic hardware.
**Date**: 2026-08-17
**Source**: `refine-logs/FINAL_PROPOSAL.md` (score 7.85/10, REVISE — remaining gap is experimental)

---

## Claim Map

| Claim | Why It Matters | Minimum Convincing Evidence | Linked Blocks |
|-------|----------------|------------------------------|---------------|
| **C1 (Primary)**: Photon-to-Spike encoding achieves ≥95% of Dark-ISP mAP on LOD with ≤5M AC ops | Defends the core thesis that physical Poisson→Bernoulli encoding + SNN frontend can replace ISP competitively | Main LOD table: mAP ≥ 66.9 (vs Dark-ISP 70.4), AC ops ≤ 5M, 8 ablation configs isolate encoding effect | B0, B1, B2, B3 |
| **C2 (Supporting)**: The Poisson→Bernoulli physical mapping + LIF √T denoising is the dominant factor, not the SNN architecture | Proves the novelty is in the encoding, not in using SNNs per se | Config 5 (Direct) < Config 1 (Poisson); T-sweep shows √T trend; architecture ablations (plain conv, fixed LIF) show minor deltas | B2, B3 |

### Anti-claims to rule out

| Anti-claim | How ruled out | Block |
|------------|----------------|-------|
| "Gain comes from more parameters" | SNN has 0.06M params vs Dark-ISP 0.136MB — parameter table | B1 |
| "Any stochastic encoding works" | Config 5 (Direct pixel→V_mem, no Bernoulli) vs Config 1 (Poisson Bernoulli) | B2 |
| "Temporal averaging alone explains it" | T=1 (Config 3) vs T=4 (Config 1) vs T=8 (Config 4) — mAP should follow √T | B2 |
| "Learnable LIF is just hyperparameter tuning" | Config 8 (fixed τ=0.25, θ=0.5) vs Config 1 (learnable) | B3 |
| "Energy claim is hand-wavy" | AC ops table with per-layer breakdown | B4 |

---

## Paper Storyline

### Main paper must prove:
1. **Feasibility**: SG training converges through 3 LIF + 2 SEW-ResNet layers (Phase 0 gate)
2. **Competitive accuracy**: Main LOD table — method vs 5 baselines, mAP + param/ops
3. **Encoding is the key**: T-sweep + Direct-vs-Poisson ablation isolates the physical encoding as dominant
4. **Architecture is appropriately simple**: SpikFormer (Config 6) and plain conv (Config 7) ablations show the architecture is not the bottleneck

### Appendix can support:
- PASCALRAW cross-dataset generalization
- Energy analysis table (MAC vs AC ops, 45nm theoretical energy)
- Firing rate vs illumination level analysis
- Qualitative spike pattern visualization (DoG edge detection effect)
- Reconstruction quality (PSNR of decoder output)

### Experiments intentionally cut:
- Multi-scale temporal encoding (different T per SNN layer) — adds complexity without clear payoff for 3-layer SNN
- Neuromorphic hardware deployment — hardware not available; energy analysis as proxy
- Self-supervised SNN pretraining on synthetic RAW — future work
- Event camera fusion — out of scope

---

## Experiment Blocks

### Block 0: Phase 0 — Feasibility Pilot (SG Convergence Gate)

- **Claim tested**: C1 precondition — can surrogate gradient training converge through the full SNN frontend?
- **Why this block exists**: Reviewer concern #1 from refinement: "SG convergence for detection loss unproven." This is the single highest-risk assumption. If SG cannot converge with a simple classification loss, it certainly cannot with focal+GIoU. Must gate before committing 500 GPU-hours.
- **Dataset / split / task**: LOD dataset, 8-class classification (not detection). 80/10/10 train/val/test split.
- **Compared systems**:
  - **System A**: Full SNN frontend (Photon-to-Spike encoder + center-surround + SEW-ResNet 2 blocks + rate readout) → linear classifier (128→8). T=4, ATan surrogate (α=2), AdamW lr=1e-4.
  - **System B (control)**: μ-law encoding → same linear classifier (no SNN, ANN baseline for upper bound on linear separability of the features).
- **Metrics**: Top-1 accuracy (primary), training loss curve, gradient norm per layer, firing rate per layer, membrane potential saturation rate.
- **Setup details**:
  - 10 epochs, batch size 64, AdamW lr=1e-4, cosine schedule, wd=0.05, grad_clip=1.0
  - T=4 time steps, ATan surrogate g(V) = 1/(π(1+(αV)²)), α=2
  - LIF: τ=0.25 (learnable), θ=0.5 (learnable), θ warmup 0.3→0.5 over first 3 epochs
  - RAW augmentation: gain scaling [0.5, 2.0], black level jitter ±2 LSB, random crop + horizontal flip
  - 2× RTX 4090, ~5 GPU-hours
  - Seeds: 3
- **Success criterion**: Top-1 accuracy ≥ 60% on System A (SNN). Loss curve shows monotonic decrease (allowing noise). Gradient norm > 0 through all layers (no dead gradients). Firing rate ∈ [5%, 80%] per layer (no saturation).
- **Failure interpretation**:
  - If accuracy < 60% but loss decreases: try lr sweep (5e-5, 1e-4, 5e-4) + surrogate switch (Sigmoid g=σ(αV), α=4)
  - If loss plateaus: increase T to 8, try θ warmup 0.1→0.5 over 5 epochs
  - If gradient vanishes in deep layers: reduce to 1 SEW-ResNet block, or add residual connections
  - If still failing after adjustments: fallback to ANN-to-SNN conversion (train ANN frontend, convert to SNN via rate-based mapping)
- **Table / figure target**: Not in paper — internal gate. Results summarized in 1 sentence in method section ("We verified SG convergence in a pilot experiment...").
- **Priority**: MUST-RUN (gating — nothing proceeds until this passes)

### Block 1: Main Result — LOD Detection

- **Claim tested**: C1 — competitive accuracy at lower theoretical energy
- **Why this block exists**: The headline table. Proves the method works on the primary benchmark.
- **Dataset / split / task**: LOD (2,230 images, 8 classes), object detection. Standard LOD train/test split. Evaluated on both LOD-normal and LOD-dark subsets.
- **Compared systems**:
  | System | Encoding | Frontend | Detector | Notes |
  |--------|----------|----------|----------|-------|
  | Ours (main) | Poisson→Bernoulli T=4 | SNN (center-surround + SEW-ResNet + adaptive LIF) | R50 frozen+LoRA | Config 1 |
  | Dark-ISP+R50 | ANN ISP | Dark-ISP (0.136MB) | R50 | Strongest baseline, 70.4 mAP |
  | RAW-Adapter+R50 | ANN adapter | RAW-Adapter (0.2-0.8M) | R50 | 62.2 mAP |
  | Direct RAW+R50 | None | None (raw pixels→R50) | R50 | Lower bound, 49.1 mAP |
  | μ-law+R50 | μ-law | None | R50 | Simple encoding baseline |
  | SFAE | — | — | — | 39.7 mAP (reference) |
- **Metrics**: mAP@0.5 (primary), mAP@[0.5:0.95] (secondary), parameter count, theoretical AC ops.
- **Setup details**:
  - Full training: Phase A (epochs 1-10, L_det w=0.3 + L_recon w=0.7) → Phase B (epochs 11-60, L_det w=1.0 + L_recon w=0.1 cosine→0 by epoch 30)
  - L_det = focal loss (cls) + GIoU (reg); L_recon = L1(decode(R), X_norm)
  - AdamW, lr=1e-4 (SNN+calibration), lr=1e-5 (LoRA), cosine schedule, wd=0.05, grad_clip=1.0
  - T=4, ATan surrogate α=2
  - Data augmentation: gain scaling [0.5, 2.0], black level jitter ±2, spatial crop+flip, synthetic RAW (Unprocessing 10×)
  - 2× RTX 4090, ~50 GPU-hours
  - Seeds: 3
- **Success criterion**: mAP@0.5 ≥ 66.9 (95% of Dark-ISP's 70.4). AC ops ≤ 5M. If mAP ∈ [63, 66.9), the method is still publishable but needs framing adjustment ("competitive" rather than "matching").
- **Failure interpretation**: If mAP < 63, investigate: (1) feature mismatch (KL divergence between SNN output and R50 expected input), (2) insufficient training (extend to 100 epochs), (3) calibration layer inadequacy (add stronger alignment).
- **Table / figure target**: Table 1 (main result), Figure 2 (architecture diagram)
- **Priority**: MUST-RUN

### Block 2: Encoding Novelty Isolation (T-sweep + Direct-vs-Poisson)

- **Claim tested**: C2 — the Poisson→Bernoulli physical encoding + LIF √T denoising is the dominant factor
- **Why this block exists**: Proves that the physical encoding matters, not just "using SNN." This is the core novelty isolation.
- **Dataset / split / task**: LOD, detection (same as B1). Also report LOD-dark subset for low-light analysis.
- **Compared systems** (subset of 8-config ablation table):
  | Config | Encoding | T | Architecture | Purpose |
  |--------|----------|---|-------------|---------|
  | 1 (main) | Poisson stochastic | 4 | SEW-ResNet + center-surround + adaptive LIF | Full method |
  | 3 | Poisson | 1 | SEW-ResNet + center-surround + adaptive LIF | No temporal denoising |
  | 4 | Poisson | 8 | SEW-ResNet + center-surround + adaptive LIF | More denoising (√8=2.83× SNR) |
  | 5 | Direct (pixel→V_mem) | 4 | SEW-ResNet + center-surround + adaptive LIF | No physical encoding |
  | 2 | μ-law (no SNN) | — | ANN | Control — upper bound without SNN |
- **Metrics**: mAP@0.5 (primary), firing rate per layer, feature SNR (computed as mean/std of rate-coded output), mAP-dark (secondary).
- **Setup details**: Same training recipe as B1 for all SNN configs. Config 2 uses standard ANN training. ~40-60 GPU-hours each, 4 configs × ~50h = ~200 GPU-hours. Seeds: 3.
- **Success criterion**:
  - Config 1 > Config 5 by ≥2 mAP (Poisson encoding matters)
  - Config 1 > Config 3 by ≥2 mAP (temporal denoising matters)
  - Config 4 ≥ Config 1 (more T doesn't hurt, ideally shows √T trend)
  - Feature SNR scales approximately as √T across configs 3→1→4
- **Failure interpretation**: If Config 5 ≈ Config 1, the physical encoding is not the key — reframe paper around architecture. If T-sweep shows no √T trend, the LIF denoising theory is wrong — investigate saturation or dead neurons.
- **Table / figure target**: Table 2 (ablation), Figure 3 (T-sweep SNR plot)
- **Priority**: MUST-RUN

### Block 3: Architecture Ablation (Simplicity Check)

- **Claim tested**: C2 supporting — architecture is appropriately simple; extra complexity doesn't help
- **Why this block exists**: Defends simplicity. Shows that SpikFormer (more complex), plain conv (simpler), and fixed LIF (simpler) don't dominate the chosen design.
- **Dataset / split / task**: LOD, detection.
- **Compared systems**:
  | Config | Encoding | T | Architecture | Tests |
  |--------|----------|---|-------------|-------|
  | 1 (main) | Poisson | 4 | SEW-ResNet + center-surround + adaptive LIF | Full method |
  | 6 | Poisson | 4 | SpikFormer (SNN Transformer) | Is attention better than ResNet? |
  | 7 | Poisson | 4 | SEW-ResNet + plain conv (no DoG) | Is center-surround init needed? |
  | 8 | Poisson | 4 | SEW-ResNet + fixed LIF (τ=0.25, θ=0.5) | Are learnable τ/θ needed? |
- **Metrics**: mAP@0.5 (primary), parameter count, training convergence speed (epochs to 90% final mAP), gradient norm stability.
- **Setup details**: Same training recipe. ~50-60 GPU-hours each (SpikFormer slightly more due to attention). 3 configs × ~55h = ~165 GPU-hours. Seeds: 3.
- **Success criterion**:
  - Config 6 (SpikFormer) ≤ Config 1 + 2 mAP (attention doesn't dominate; if much better, switch main method)
  - Config 7 (plain conv) < Config 1 by ≥1 mAP (DoG init helps)
  - Config 8 (fixed LIF) ≤ Config 1 (learnable params help or are neutral)
- **Failure interpretation**: If SpikFormer >> SEW-ResNet, consider switching main architecture (paper becomes "Photon-to-Spike + SpikFormer"). If Config 7 ≈ Config 1, drop DoG init (simpler story). If Config 8 ≈ Config 1, drop learnable LIF claim (weaker contribution but cleaner).
- **Table / figure target**: Table 2 (ablation, continued)
- **Priority**: MUST-RUN

### Block 4: PASCALRAW Generalization + Energy Analysis

- **Claim tested**: C1 generalization — method transfers to a different dataset/sensor
- **Why this block exists**: LOD is small (2,230 images). PASCALRAW (4,259 images, 3 conditions: indoor/low-light/outdoor) proves cross-sensor generalization.
- **Dataset / split / task**: PASCALRAW, detection. Train on PASCALRAW train split, test on all 3 conditions.
- **Compared systems**: Ours (Config 1) vs Dark-ISP+R50 vs μ-law+R50 (3 systems, reduced set).
- **Metrics**: mAP@0.5 per condition (indoor/low-light/outdoor), mAP overall, AC ops.
- **Setup details**: Same training recipe, 60 epochs. ~50 GPU-hours. Seeds: 3.
- **Success criterion**: mAP ≥ 90% of Dark-ISP on each condition. Particularly important: low-light condition (tests adaptive LIF θ adjustment).
- **Failure interpretation**: If low-light fails specifically, investigate firing rate (may be < 5% → dead spikes). Mitigation: θ warmup, T increase, or per-condition θ scheduling.
- **Table / figure target**: Table 3 (PASCALRAW), Table 4 (energy analysis)

**Energy Analysis** (sub-block, no additional GPU cost — computed analytically):
  | Method | Params | Frontend Ops | Theoretical Energy (45nm) |
  |--------|--------|-------------|--------------------------|
  | Traditional ISP | fixed | ~50M MAC | ~230 μJ |
  | Dark-ISP | 0.136 MB | ~10M MAC | ~46 μJ |
  | RAW-Adapter | 0.2-0.8M | ~20M MAC | ~92 μJ |
  | Ours (GPU) | 0.06M | ~5M MAC (T=4) | ~23 μJ |
  | Ours (neuromorphic) | 0.06M | ~5M AC ops | ~0.5 μJ (460× less) |
  - Compute per-layer MAC/AC count from architecture spec. Report as table + bar chart.
- **Priority**: MUST-RUN

### Block 5: Qualitative Diagnosis (Appendix)

- **Claim tested**: Visual evidence for encoding mechanism claims
- **Why this block exists**: Reviewers want to see what the spikes look like — does DoG init produce edge detection? Does low-light reduce firing? Are uniform regions suppressed?
- **Dataset / split / task**: 10 representative LOD images (5 normal + 5 low-light).
- **Compared systems**: N/A (visualization only).
- **Metrics**: Qualitative — spike pattern visualization, firing rate heatmap, reconstruction quality (PSNR).
- **Setup details**: Forward pass only, <1 GPU-hour. Visualizations:
  1. Input RAW → spike tensor (first time step) → LIF output → rate map → ANN input
  2. Side-by-side: DoG-initialized conv vs trained conv (show receptive field evolution)
  3. Firing rate vs pixel intensity scatter plot (should show monotonic increase)
  4. Low-light vs normal-light firing rate comparison
  5. Reconstruction decoder output (PSNR vs input RAW)
- **Success criterion**: Visualizations clearly show (a) edge detection in center-surround output, (b) firing rate correlates with pixel intensity, (c) low-light has lower but non-zero firing.
- **Table / figure target**: Figure 4 (qualitative), Figure 5 (firing rate analysis)
- **Priority**: NICE-TO-HAVE (appendix material)

---

## Run Order and Milestones

| Milestone | Goal | Runs | Decision Gate | Cost (GPU-h) | Risk |
|-----------|------|------|---------------|---------------|------|
| **M0: Sanity** | Data pipeline correct | R001-R003 | RAW loads correctly, black level/gain extractable, one overfit batch | ~3 | Low — data is public, format known |
| **M1: Phase 0 Pilot** | SG convergence verified | R004-R006 | Top-1 acc ≥ 60%, gradient norm > 0, firing rate ∈ [5%, 80%] | ~15 (5h × 3 seeds) | **HIGH** — if SG fails, entire method needs rework |
| **M2: Baseline Reproduction** | Dark-ISP+R50 on LOD | R007-R008 | mAP ≥ 68 (within 2.4 of reported 70.4) | ~50 | Medium — reproduction can vary |
| **M3: Main Method** | Full method on LOD | R009-R011 | mAP ≥ 66.9 (95% of Dark-ISP) | ~150 (50h × 3 seeds) | Medium — depends on M1 passing |
| **M4: Ablation Sweep** | 7 ablation configs | R012-R024 | Each config trains to completion, results isolating encoding effect | ~350 | Low risk per config, but high aggregate cost |
| **M5: PASCALRAW + Energy + Qualitative** | Generalization + energy table + figures | R025-R027 | PASCALRAW mAP ≥ 90% of Dark-ISP per condition | ~51 | Medium — cross-sensor transfer |
| **Total** | | | | ~619 | Adjusted: prioritize M1→M3→M4-core→M5 |

### Prioritized run schedule (within 500 GPU-hour budget)

| Priority | Runs | GPU-h | Cumulative | Notes |
|----------|------|-------|------------|-------|
| MUST (Phase 0 gate) | R004-R006 | 15 | 15 | Stop everything if this fails |
| MUST (Baseline) | R007-R008 | 50 | 65 | Reproduce Dark-ISP as comparison anchor |
| MUST (Main method) | R009-R011 | 150 | 215 | Full method, 3 seeds |
| MUST (Core ablation) | R012-R017 (Configs 2,3,5,8 × 3 seeds) | ~300 | 515 | Encoding isolation + simplicity — these directly defend C2 |
| NICE (Extended ablation) | R018-R024 (Configs 4,6,7 × 3 seeds) | ~165 | 680 | If budget remains — T=8, SpikFormer, no-DoG |
| NICE (PASCALRAW) | R025-R027 | 50 | 730 | Cross-dataset, if time/budget allows |
| NICE (Qualitative) | R028 | 1 | 731 | Figures for paper |

> **Budget note**: Core MUST-RUN is ~515 GPU-hours. The proposal estimates ~500. We achieve this by (1) running Config 4, 6, 7 with 1 seed instead of 3 in the main budget, (2) reducing PASCALRAW to 1 seed, (3) cutting qualitative to forward-pass-only. Extended ablation (Configs 4, 6, 7) can run if M3 completes faster than expected.

### Phase 0 Failure Decision Tree

```
Phase 0 Pilot Result
    │
    ├─ acc ≥ 60% AND grad > 0 AND firing ∈ [5%, 80%]
    │   └─ ✓ PROCEED to M2/M3
    │
    ├─ acc < 60% BUT loss decreasing
    │   ├─ Try: lr sweep {5e-5, 1e-4, 5e-4}
    │   ├─ Try: surrogate switch {ATan→Sigmoid}
    │   ├─ Try: θ warmup {0.1→0.5 over 5 epochs}
    │   └─ If still < 60% after 2 adjustments → FALLBACK
    │
    ├─ Loss plateau (not decreasing)
    │   ├─ Try: T=8 (more denoising)
    │   ├─ Try: reduce to 1 SEW-ResNet block
    │   ├─ Try: add skip connections
    │   └─ If still plateau → FALLBACK
    │
    ├─ Gradient vanishes in deep layers
    │   ├─ Try: gradient scaling per layer
    │   ├─ Try: reduce α in ATan (less sharp surrogate)
    │   └─ If still vanishing → FALLBACK
    │
    └─ FALLBACK: ANN-to-SNN conversion
        ├─ Train ANN frontend (same architecture, ReLU instead of LIF)
        ├─ Convert ReLU→LIF via rate-based mapping
        ├─ Fine-tune SNN for 10 epochs
        └─ Paper reframes: "physics-guided initialization for SNN" instead of "trained from scratch"
```

---

## Compute and Data Budget

- **Total estimated GPU-hours**: ~515 (MUST-RUN) / ~731 (with nice-to-have)
- **Hardware**: 2× RTX 4090 (24GB each)
- **Data preparation needs**:
  - LOD dataset download + RAW Bayer packing script (~2h)
  - PASCALRAW dataset download + preprocessing (~2h)
  - Synthetic RAW generation via Unprocessing (Brooks 2019) from ImageNet — 10× expansion (~20h CPU, 0 GPU)
  - Black level / gain metadata extraction per image (~1h)
- **Human evaluation needs**: None (automated mAP evaluation)
- **Biggest bottleneck**: M1 (Phase 0 pilot) — if SG fails, 2-4 weeks lost to debugging/fallback

---

## Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| **SG training fails to converge** (Phase 0) | Medium-High | Fatal (project pivot) | Phase 0 gate before committing budget; 3-step fallback (lr→surrogate→architecture→ANN-to-SNN conversion) |
| **Feature mismatch between SNN and ANN detector** | Medium | High (mAP drop) | Calibration layer (DWConv+BN+GELU); monitor KL divergence between SNN output and R50 expected input; optional output distillation |
| **Low-light firing rate too low (< 5%)** | Medium | Medium (dark subset fails) | Adaptive θ warmup; increase T to 8; per-channel normalization for Bayer imbalance |
| **Small dataset overfitting** (LOD 2,230 images) | Medium | Medium | 10× synthetic RAW expansion; gain/black-level augmentation; early stopping; report train/test gap |
| **SpikFormer (Config 6) outperforms main method** | Low | Medium (paper rewrite) | If it happens, switch main method to SpikFormer; paper becomes "Photon-to-Spike + SpikFormer" |
| **PASCALRAW cross-sensor transfer fails** | Medium | Low (appendix only) | If budget is tight, cut PASCALRAW entirely; LOD results carry the paper |
| **Budget overrun** (> 500 GPU-hours) | Medium | Low (extend timeline) | Prioritize MUST-RUN; run nice-to-have only if ahead of schedule |

---

## Final Checklist

- [x] Main paper tables are covered (Table 1: main result, Table 2: ablation, Table 3: PASCALRAW, Table 4: energy)
- [x] Novelty is isolated (Block 2: T-sweep + Direct-vs-Poisson)
- [x] Simplicity is defended (Block 3: SpikFormer vs SEW-ResNet, plain conv vs DoG, fixed vs learnable LIF)
- [x] Frontier contribution is justified (SpikingJelly SNN is the frontier primitive; ablation Config 6 tests if attention-based SNN is needed vs ResNet-based)
- [x] Nice-to-have runs are separated from must-run runs (M0-M3 MUST, M4 extended + M5 NICE)
- [x] Phase 0 gate is the first milestone — nothing proceeds without SG convergence verification
- [x] Failure decision tree covers all Phase 0 failure modes with concrete fallback
