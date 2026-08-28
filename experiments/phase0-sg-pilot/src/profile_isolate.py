"""Isolate: does running no-grad forwards BEFORE training steps poison speed?"""
import os, sys, time, yaml
import torch
import torch.nn.functional as F

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_DIR)
from src.model import PhotonToSpikeSNN

with open(os.path.join(PROJ_DIR, "configs", "config.yaml")) as f:
    config = yaml.safe_load(f)

device = "mps"
model = PhotonToSpikeSNN(config).to(device)
opt = torch.optim.AdamW(model.parameters(), lr=1e-4)
x = torch.randn(32, 4, 128, 128, device=device)
y = torch.randint(0, 8, (32,), device=device)

def timed_step(tag):
    torch.mps.synchronize()
    t0 = time.time()
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    opt.zero_grad()
    loss.backward()
    opt.step()
    torch.mps.synchronize()
    print(f"{tag}: {time.time()-t0:.3f}s")

print("--- Phase 1: normal steps (baseline) ---")
for i in range(3):
    timed_step(f"baseline step {i}")

print("--- Phase 2: 6 no-grad forwards ---")
with torch.no_grad():
    for _ in range(6):
        model(x)
torch.mps.synchronize()

print("--- Phase 3: steps again after no-grad forwards ---")
for i in range(3):
    timed_step(f"post-nograd step {i}")
