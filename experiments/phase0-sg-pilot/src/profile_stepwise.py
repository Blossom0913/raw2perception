"""Time each full step individually to see if slowness grows or is constant."""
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

for i in range(10):
    torch.mps.synchronize()
    t0 = time.time()
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    opt.zero_grad()
    loss.backward()
    opt.step()
    torch.mps.synchronize()
    print(f"step {i}: {time.time()-t0:.3f}s  mem={torch.mps.current_allocated_memory()/1e9:.2f}GB")
