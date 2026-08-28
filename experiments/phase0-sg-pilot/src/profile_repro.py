"""Replicate profile_step.py exactly but with per-iteration timing."""
import os, sys, time, yaml, gc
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

def bench_iter(fn, name, n=5):
    fn()  # warmup
    torch.mps.synchronize()
    for i in range(n):
        t0 = time.time()
        fn()
        torch.mps.synchronize()
        print(f"{name} iter {i}: {time.time()-t0:.3f}s mem={torch.mps.current_allocated_memory()/1e9:.2f}GB")

def fwd_only():
    with torch.no_grad():
        model(x)

def fwd_grad():
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    return loss

bench_iter(fwd_only, "forward (no grad)", n=3)

loss = fwd_grad()          # graph built, never backwarded
torch.mps.synchronize()
print(f"retained graph built, mem={torch.mps.current_allocated_memory()/1e9:.2f}GB")

def bwd():
    global loss
    opt.zero_grad()
    loss = fwd_grad()
    loss.backward()

bench_iter(bwd, "fwd+backward", n=5)
