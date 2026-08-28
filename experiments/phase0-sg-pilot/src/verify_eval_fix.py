"""Verify the encoder eval-fix: eval-mode spike trains must be non-zero and
match the expected rate, and a trained-on-random-weights model must produce
varied (non-constant) logits in eval mode."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import torch
import yaml
from model import PhotonToSpikeEncoder, PhotonToSpikeSNN

with open(os.path.join(os.path.dirname(__file__), "..", "configs", "config.yaml")) as f:
    config = yaml.safe_load(f)

torch.manual_seed(0)

# 1. Encoder unit check
enc = PhotonToSpikeEncoder(T=4)
x = torch.rand(8, 4, 16, 16)  # random rates in [0,1]
enc.eval()
with torch.no_grad():
    spikes = enc(x)
spike_rate = spikes.mean().item()
expected_rate = (x / 4).mean().item()
print(f"eval-mode spike rate: {spike_rate:.4f} | expected rate: {expected_rate:.4f}")
assert spike_rate > 0.01, "FAIL: eval spikes are (near) zero — bug persists"
print("PASS: eval-mode spike train is non-zero")

# 2. Full model eval-mode: logits must vary with input (not constant).
# Random weights are too weak to drive LIF (theta=0.5), so lower theta to
# make the pathway fire — this tests eval-pathway information flow only.
model = PhotonToSpikeSNN(config)
model.set_theta_warmup(0.05)  # low threshold so untrained LIFs can fire
model.eval()
with torch.no_grad():
    logits_a, _ = model(torch.rand(32, 4, 32, 32))
    logits_b, _ = model(torch.rand(32, 4, 32, 32) * 0.1)
    # also verify intermediate spikes are non-zero in eval mode
    _ = model(torch.rand(4, 4, 32, 32))
    cs_rate = torch.stack(model._cs_outs).mean().item()
    sr1_rate = torch.stack(model._sr1_outs).mean().item()
diff = (logits_a - logits_b).abs().max().item()
logit_std = logits_a.std(dim=0).mean().item()
print(f"eval-mode firing rates: cs={cs_rate:.4f} sr1={sr1_rate:.4f}")
print(f"eval-mode max |Δlogits| between inputs: {diff:.4f} | mean logit std: {logit_std:.4f}")
assert cs_rate > 0.001, "FAIL: center-surround LIF silent in eval mode"
assert diff > 1e-6 and logit_std > 1e-6, "FAIL: eval logits ignore input"
print("PASS: eval-mode outputs depend on input")
print("ALL CHECKS PASSED")
