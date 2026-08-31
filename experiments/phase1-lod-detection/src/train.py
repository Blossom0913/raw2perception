"""
Phase 1 pilot training: detection SG convergence gate.

Two-phase loss schedule (per plan Block 1, scaled to 15 epochs):
  Phase A (epoch 0-4):  0.3 * L_det + 0.7 * L_recon
  Phase B (epoch 5-14): 1.0 * L_det + 0.1 * L_recon
L_det = focal (cls) + GIoU (reg); L_recon = L1(decode(rate_map), RAW_norm).

Systems:
  snn    — System A (main): SNN frontend + calibration + frozen R50 + FCOS head
  direct — System B (control): RAW -> conv stem -> frozen R50 + head (no SNN)

Usage:
  python src/train.py --config configs/config.yaml --system snn --seed 42
"""

import os
import sys
import json
import time
import argparse
import random

import numpy as np
import torch
import yaml

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "eval"))
from dataset import create_det_loaders  # noqa: E402
from model import SNNDetector, DirectDetector  # noqa: E402
from losses import fcos_assign, focal_loss, giou_loss, decode_ltrb  # noqa: E402
from evaluate import evaluate_model  # noqa: E402


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def compute_det_loss(cls_logits, ltrb, boxes_list, num_classes, stride):
    """Focal + GIoU over one batch. cls_logits/ltrb: [B,C,H,W] / [B,4,H,W]."""
    B, C, fh, fw = cls_logits.shape
    cls_flat = cls_logits.permute(0, 2, 3, 1).reshape(-1, C)
    ltrb_flat = ltrb.permute(0, 2, 3, 1).reshape(-1, 4)

    labels_all = []
    ltrb_all = []
    for i in range(B):
        labels, targets = fcos_assign(fh, fw, stride, boxes_list[i],
                                      cls_flat.device)
        labels_all.append(labels)
        ltrb_all.append(targets)
    labels = torch.cat(labels_all)
    targets = torch.cat(ltrb_all)

    l_cls = focal_loss(cls_flat, labels, num_classes)

    pos = (labels >= 0) & (labels < num_classes)
    if pos.any():
        pred_boxes = decode_ltrb(ltrb_flat[pos], stride, fh, fw)
        tgt_boxes = decode_ltrb(targets[pos], stride, fh, fw)
        # Clamp target boxes to image bounds for GIoU
        H, W = fh * stride, fw * stride
        tgt_boxes[:, 0::2] = tgt_boxes[:, 0::2].clamp(0, W)
        tgt_boxes[:, 1::2] = tgt_boxes[:, 1::2].clamp(0, H)
        l_reg = giou_loss(pred_boxes, tgt_boxes)
    else:
        l_reg = cls_logits.sum() * 0.0
    return l_cls, l_reg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, default="configs/config.yaml")
    parser.add_argument("--system", type=str, choices=["snn", "direct"], default="snn")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=str, default="results")
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    tcfg = config["training"]
    dcfg = config["data"]
    run_name = f"R10{0 if args.system == 'snn' else 1}_{args.system}_seed{args.seed}"
    log_path = os.path.join("logs", f"{run_name}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")

    set_seed(args.seed)
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    log(f"=== {run_name} | device={device} ===")

    loaders = create_det_loaders(config)
    num_classes = dcfg["num_classes"]

    if args.system == "snn":
        model = SNNDetector(config).to(device)
    else:
        model = DirectDetector(config).to(device)
    trainable = [p for p in model.parameters() if p.requires_grad]
    log(f"Trainable params: {sum(p.numel() for p in trainable):,}")

    optimizer = torch.optim.AdamW(
        trainable, lr=tcfg["lr"], weight_decay=tcfg["weight_decay"])
    epochs = tcfg["epochs"]
    warmup = config.get("theta_warmup", {})
    theta_start, theta_end, theta_epochs = (
        warmup.get("start", 0.3), warmup.get("end", 0.5), warmup.get("epochs", 3))
    phase_a_epochs = tcfg.get("phase_a_epochs", 5)
    w_det_a, w_recon_a = tcfg.get("phase_a_weights", [0.3, 0.7])
    w_det_b, w_recon_b = tcfg.get("phase_b_weights", [1.0, 0.1])

    epoch_log = []
    best_val_map = -1.0
    H, W = dcfg["input_size"]

    for epoch in range(epochs):
        if args.system == "snn" and epoch < theta_epochs:
            frac = epoch / max(1, theta_epochs - 1)
            model.set_theta_warmup(theta_start + frac * (theta_end - theta_start))

        if epoch < phase_a_epochs:
            w_det, w_recon = w_det_a, w_recon_a
        else:
            w_det, w_recon = w_det_b, w_recon_b

        # LR: cosine
        lr = tcfg["lr"] * 0.5 * (1 + np.cos(np.pi * epoch / epochs))
        for g in optimizer.param_groups:
            g["lr"] = lr

        model.train()
        # FrozenR50 stays in eval internally (its train() is overridden)
        totals = {"det": 0.0, "cls": 0.0, "reg": 0.0, "recon": 0.0}
        n_batches = 0
        t0 = time.time()
        for bi, (imgs, boxes_list, _) in enumerate(loaders["train"]):
            imgs = imgs.to(device)
            out = model(imgs)
            l_cls, l_reg = compute_det_loss(out["cls"], out["ltrb"],
                                            boxes_list, num_classes,
                                            model.stride)
            l_det = l_cls + l_reg
            if out["recon"] is not None:
                l_recon = torch.abs(out["recon"] - imgs).mean()
            else:
                l_recon = imgs.sum() * 0.0
            loss = w_det * l_det + w_recon * l_recon

            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(trainable, tcfg["grad_clip"])
            optimizer.step()

            totals["det"] += l_det.item()
            totals["cls"] += l_cls.item()
            totals["reg"] += l_reg.item()
            totals["recon"] += l_recon.item()
            n_batches += 1
            if bi % 20 == 0:
                log(f"  Epoch {epoch} | Batch {bi}/{len(loaders['train'])} | "
                    f"det {l_det.item():.4f} (cls {l_cls.item():.4f} reg "
                    f"{l_reg.item():.4f}) recon {l_recon.item():.4f}")

        # Validation mAP
        val_map, val_per_class = evaluate_model(model, loaders["val"],
                                                num_classes, device)

        # Monitoring: grad norms / firing / saturation on one fixed train batch
        model.train()
        mon_imgs, mon_boxes, _ = next(iter(loaders["train"]))
        mon_imgs = mon_imgs.to(device)
        out = model(mon_imgs)
        l_cls, l_reg = compute_det_loss(out["cls"], out["ltrb"], mon_boxes,
                                        num_classes, model.stride)
        l_det = l_cls + l_reg
        l_det.backward()
        grad_norms = {}
        for name, p in model.named_parameters():
            if p.requires_grad and p.grad is not None:
                if any(k in name for k in ["frontend", "calibration"]):
                    # Aggregate per top-level SNN layer
                    key = name.split(".")[1] if name.startswith("frontend") else name.split(".")[0]
                    grad_norms[key] = grad_norms.get(key, 0.0) + p.grad.norm().item() ** 2
        grad_norms = {k: v ** 0.5 for k, v in grad_norms.items()}
        model.zero_grad(set_to_none=True)

        firing = model.firing_rates() if args.system == "snn" else {}
        sat = model.saturation_rates() if args.system == "snn" else {}
        sat_max = max(sat.values()) if sat else 0.0
        learnable = {}
        if args.system == "snn":
            for name, lif in model.frontend.all_lifs:
                learnable[f"{name}_tau"] = round(lif.tau.item(), 4)
                learnable[f"{name}_theta"] = round(lif.theta.item(), 4)

        epoch_log.append({
            "epoch": epoch,
            "loss_det": totals["det"] / n_batches,
            "loss_cls": totals["cls"] / n_batches,
            "loss_reg": totals["reg"] / n_batches,
            "loss_recon": totals["recon"] / n_batches,
            "val_map50": val_map,
            "grad_norms": grad_norms,
            "firing_rates": firing,
            "saturation_max": sat_max,
            "saturation": sat,
            "learnable_params": learnable,
            "lr": lr,
            "epoch_time_s": round(time.time() - t0, 1),
        })
        log(f"Epoch {epoch} | L_det {totals['det']/n_batches:.4f} | "
            f"val mAP@0.5 {val_map:.2f} | time {time.time()-t0:.0f}s | "
            f"firing { {k: round(v,3) for k,v in firing.items()} } | "
            f"sat_max {sat_max:.3f}")

        if val_map > best_val_map:
            best_val_map = val_map
            torch.save({"model": model.state_dict(), "epoch": epoch,
                        "val_map": val_map},
                       os.path.join("checkpoints", f"best_{args.system}_seed{args.seed}.pt"))

    # Test eval with best checkpoint
    ckpt = torch.load(os.path.join("checkpoints",
                                   f"best_{args.system}_seed{args.seed}.pt"),
                      map_location=device)
    model.load_state_dict(ckpt["model"])
    test_map, test_per_class = evaluate_model(model, loaders["test"],
                                              num_classes, device)
    log(f"=== Test mAP@0.5 (best val epoch {ckpt['epoch']}): {test_map:.2f} ===")
    log(f"Per-class AP: { {k: round(v,1) for k,v in test_per_class.items()} }")

    results = {
        "stage": "phase1_pilot",
        "system": args.system,
        "seed": args.seed,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "metrics": {
            "epochs": epoch_log,
            "final_grad_norms": grad_norms,
            "final_firing_rates": firing,
            "test_map50": test_map,
            "test_per_class": {str(k): v for k, v in test_per_class.items()},
            "best_val_map50": best_val_map,
        },
    }
    out_json = os.path.join(args.output_dir,
                            f"phase1_pilot_{args.system}_seed{args.seed}_train.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    log(f"Results saved to {out_json}")


if __name__ == "__main__":
    main()
