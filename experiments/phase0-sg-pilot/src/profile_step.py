"""Profile a single training step to find the 26s/step bottleneck."""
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

def bench(fn, name, n=5):
    fn()  # warmup
    torch.mps.synchronize()
    t0 = time.time()
    for _ in range(n):
        fn()
    torch.mps.synchronize()
    print(f"{name}: {(time.time()-t0)/n:.3f}s")

def full_step():
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    opt.zero_grad(); loss.backward(); opt.step()

def fwd_only():
    with torch.no_grad():
        model(x)

def fwd_grad():
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    return loss

bench(fwd_only, "forward (no grad)")
loss = fwd_grad()
torch.mps.synchronize()
def bwd():
    global loss
    opt.zero_grad()
    loss = fwd_grad()
    loss.backward()
bench(bwd, "forward+backward")
bench(lambda: opt.step(), "optimizer step")
bench(full_step, "full step")

print(f"MPS memory: {torch.mps.current_allocated_memory()/1e9:.2f} GB allocated")
