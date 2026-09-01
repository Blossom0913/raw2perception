"""Smoke test: 2-batch forward/backward for both systems + eval path."""
import sys, os, time
sys.path.insert(0, "src")
sys.path.insert(0, "eval")
import torch, yaml

from dataset import create_det_loaders
from model import (SNNDetector, DirectDetector, SNNStrongCalDetector,
                   DirectRateDetector)
from losses import fcos_assign, focal_loss, giou_loss
from evaluate import evaluate_model

with open("configs/config.yaml") as f:
    config = yaml.safe_load(f)

device = torch.device("mps")
loaders = create_det_loaders(config)
num_classes = 8

for system, Model in [("snn", SNNDetector), ("direct", DirectDetector),
                      ("snn_strong", SNNStrongCalDetector),
                      ("direct_rate", DirectRateDetector)]:
    model = Model(config).to(device)
    trainable = [p for p in model.parameters() if p.requires_grad]
    print(f"\n--- {system}: trainable {sum(p.numel() for p in trainable):,} ---")
    opt = torch.optim.AdamW(trainable, lr=1e-4)
    model.train()
    it = iter(loaders["train"])
    t0 = time.time()
    for step in range(2):
        imgs, boxes_list, _ = next(it)
        imgs = imgs.to(device)
        out = model(imgs)
        B, C, fh, fw = out["cls"].shape
        cls_flat = out["cls"].permute(0, 2, 3, 1).reshape(-1, C)
        ltrb_flat = out["ltrb"].permute(0, 2, 3, 1).reshape(-1, 4)
        labels_all, ltrb_all = [], []
        for i in range(B):
            lab, tgt = fcos_assign(fh, fw, model.stride, boxes_list[i], device, num_classes)
            labels_all.append(lab); ltrb_all.append(tgt)
        labels = torch.cat(labels_all); targets = torch.cat(ltrb_all)
        l_cls = focal_loss(cls_flat, labels, num_classes)
        pos = (labels >= 0) & (labels < num_classes)
        print(f"  step {step}: pos locs {int(pos.sum())}/{len(labels)}, cls {l_cls.item():.4f}")
        from losses import decode_ltrb
        if pos.any():
            pos_idx = torch.nonzero(pos, as_tuple=True)[0]
            pb = decode_ltrb(ltrb_flat[pos], model.stride, fh, fw, idx=pos_idx)
            tb = decode_ltrb(targets[pos], model.stride, fh, fw, idx=pos_idx)
            tb[:, 0::2] = tb[:, 0::2].clamp(0, fw * model.stride)
            tb[:, 1::2] = tb[:, 1::2].clamp(0, fh * model.stride)
            l_reg = giou_loss(pb, tb)
            print(f"    reg {l_reg.item():.4f}")
        else:
            l_reg = out["cls"].sum() * 0.0
        if out["recon"] is not None:
            l_rec = torch.abs(out["recon"] - imgs).mean()
            print(f"    recon {l_rec.item():.4f}")
        loss = l_cls + l_reg
        opt.zero_grad(); loss.backward()
        gnorm = torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        opt.step()
        print(f"    loss {loss.item():.4f}, grad_norm {gnorm:.4f}")
    print(f"  2 steps in {time.time()-t0:.1f}s")
    if system == "snn":
        print("  firing:", {k: round(v, 3) for k, v in model.firing_rates().items()})
        print("  sat:", {k: round(v, 3) for k, v in model.saturation_rates().items()})

# Quick eval path on a subset (first 10 val images)
model = SNNDetector(config).to(device)
model.eval()
sub = torch.utils.data.Subset(loaders["val"].dataset, range(10))
sub_loader = torch.utils.data.DataLoader(sub, batch_size=4, collate_fn=loaders["val"].collate_fn)
mAP, per_class = evaluate_model(model, sub_loader, num_classes, device)
print(f"\nEval smoke (untrained, 10 imgs): mAP@0.5 = {mAP:.4f}")
print("SMOKE TEST OK")
