"""Profile ops inside one backward step to find which op dominates the 33s."""
import os, sys, yaml, time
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

# warmup
logits, _ = model(x)
loss = F.cross_entropy(logits, y)
loss.backward()
opt.zero_grad(set_to_none=True)
torch.mps.synchronize()

from torch.profiler import profile, ProfilerActivity

with profile(activities=[ProfilerActivity.CPU]) as prof:
    logits, _ = model(x)
    loss = F.cross_entropy(logits, y)
    loss.backward()
    torch.mps.synchronize()

print(prof.key_averages().table(sort_by="self_cpu_time_total", row_limit=25))
prof.export_chrome_trace("/tmp/phase0_trace.json")
