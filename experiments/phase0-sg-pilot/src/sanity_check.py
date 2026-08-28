"""M0 Sanity check: (1) data loads correctly, (2) one batch overfits.

Runs a tiny training loop on a single batch — loss should approach 0.
Also benchmarks step time to estimate pilot runtime.
"""

import os
import sys
import time
import yaml
import torch
import torch.nn.functional as F

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_DIR)

from src.model import PhotonToSpikeSNN, MuLawBaseline
from src.dataset import create_data_loaders


def main():
    with open(os.path.join(PROJ_DIR, "configs", "config.yaml")) as f:
        config = yaml.safe_load(f)

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"Device: {device}")

    loaders = create_data_loaders(config)

    # --- Check 1: one batch data stats ---
    data, labels = next(iter(loaders["train"]))
    print(f"Batch shape: {data.shape}, labels: {labels.shape}")
    print(f"Data range: [{data.min():.4f}, {data.max():.4f}]")
    assert data.shape[1] == 4, "Expected 4-channel packed RAW"
    # Gain scaling [0.5, 2.0] is applied post-normalization → range [0, 2]
    assert data.min() >= 0 and data.max() <= 2.0 + 1e-4, "Expected [0,2] (normalized + gain aug)"

    # --- Check 2: forward/backward on SNN ---
    model = PhotonToSpikeSNN(config).to(device)
    print(f"SNN params: {model.param_count:,}")
    x = data[:8].to(device)
    y = labels[:8].to(device)
    logits, feats = model(x)
    loss = F.cross_entropy(logits, y)
    loss.backward()
    grads_ok = all(p.grad is not None for p in model.parameters() if p.requires_grad)
    print(f"Forward OK: logits {logits.shape}, loss {loss.item():.4f}, grads present: {grads_ok}")

    # --- Check 3: overfit one batch (50 steps) ---
    model = PhotonToSpikeSNN(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    x = data.to(device)
    y = labels.to(device)
    print(f"\nOverfitting one batch of {x.shape[0]} samples, 60 steps:")
    for step in range(60):
        logits, _ = model(x)
        loss = F.cross_entropy(logits, y)
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if step % 10 == 0 or step == 59:
            acc = (logits.argmax(1) == y).float().mean().item()
            print(f"  step {step:3d}: loss={loss.item():.4f} acc={acc:.3f}")

    final_acc = (model(x)[0].argmax(1) == y).float().mean().item()
    print(f"\nFinal overfit acc: {final_acc:.3f}")
    if final_acc > 0.95:
        print("✅ SANITY PASS: model can overfit one batch")
    else:
        print("⚠️ SANITY WARNING: model did not reach >95% on one batch")

    # --- Check 4: speed benchmark (10 steps, full batch) ---
    model = PhotonToSpikeSNN(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    model.train()
    # warmup
    for _ in range(3):
        logits, _ = model(x)
        loss = F.cross_entropy(logits, y)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
    if device == "mps":
        torch.mps.synchronize()
    t0 = time.time()
    n_steps = 10
    for _ in range(n_steps):
        logits, _ = model(x)
        loss = F.cross_entropy(logits, y)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
    if device == "mps":
        torch.mps.synchronize()
    dt = (time.time() - t0) / n_steps
    steps_per_epoch = len(loaders["train"])
    est_epoch = dt * steps_per_epoch
    print(f"\nSpeed: {dt:.3f}s/step | {steps_per_epoch} steps/epoch | ~{est_epoch/60:.1f} min/epoch")
    print(f"Estimated pilot runtime (10 epochs x 4 runs): ~{est_epoch*10*4/3600:.2f} h")


if __name__ == "__main__":
    main()
