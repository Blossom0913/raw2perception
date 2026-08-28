"""Verify step-time stability at batch_size=16 over 30 steps."""
import os, sys, time, yaml
import torch
import torch.nn.functional as F

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_DIR)
from src.model import PhotonToSpikeSNN

with open(os.path.join(PROJ_DIR, "configs", "config.yaml")) as f:
    config = yaml.safe_load(f)
config["training"]["batch_size"] = 16

device = "mps"
model = PhotonToSpikeSNN(config).to(device)
opt = torch.optim.AdamW(model.parameters(), lr=1e-4)
x = torch.randn(16, 4, 128, 128, device=device)
y = torch.randint(0, 8, (16,), device=device)

times = []
for i in range(30):
    torch.mps.synchronize()
    t0 = time.time()
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    opt.zero_grad()
    loss.backward()
    opt.step()
    torch.mps.synchronize()
    dt = time.time() - t0
    times.append(dt)
    if i % 5 == 0 or i == 29:
        print(f"step {i:3d}: {dt:.3f}s mem={torch.mps.current_allocated_memory()/1e9:.2f}GB")

import statistics
print(f"\nmedian={statistics.median(times):.3f}s  mean={statistics.mean(times):.3f}s  max={max(times):.3f}s")
print(f"projected: 534 steps/epoch x 10 epochs x 4 runs = {534*10*4*statistics.median(times)/3600:.2f} h")
