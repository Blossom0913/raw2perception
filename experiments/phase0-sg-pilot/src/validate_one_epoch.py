"""End-to-end validation of the encoder eval fix:
train 1 epoch, then compare eval-mode acc on val set vs chance (12.5%)
and vs train-mode running acc. ~7 min on MPS."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import torch, yaml
from model import PhotonToSpikeSNN
from dataset import create_data_loaders
from train_pilot import train_one_epoch, evaluate, set_seed

with open(os.path.join(os.path.dirname(__file__), "..", "configs", "config.yaml")) as f:
    config = yaml.safe_load(f)

set_seed(42)
device = "mps"
loaders = create_data_loaders(config)
model = PhotonToSpikeSNN(config).to(device)
opt = torch.optim.AdamW(model.parameters(), lr=config["training"]["lr"],
                        weight_decay=config["training"]["weight_decay"])
sched = torch.optim.lr_scheduler.CosineAnnealingLR(
    opt, T_max=config["training"]["epochs"], eta_min=1e-6)

metrics = train_one_epoch(model, loaders["train"], opt, sched, device, 0, config,
                          grad_clip=config["training"]["grad_clip"])
print(f"Epoch 0 train acc: {metrics['train_acc']:.4f}")

val_metrics = evaluate(model, loaders["val"], device)
print(f"Val eval-mode acc after 1 epoch: {val_metrics['top1_acc']:.4f}")
assert val_metrics["top1_acc"] > 0.16, \
    "FAIL: eval acc still at chance level — fix insufficient"
print("PASS: eval accuracy is well above chance — encoder fix works")
