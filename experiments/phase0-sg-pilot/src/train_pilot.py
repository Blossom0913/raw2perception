"""
Phase 0 Pilot Training Script — SG Convergence Verification

Trains SNN frontend (System A) or μ-law baseline (System B) on LOD classification.
10 epochs, AdamW, cosine schedule, per-epoch metrics logging.

Usage:
    python src/train_pilot.py --config configs/config.yaml --system snn --seed 42
    python src/train_pilot.py --config configs/config.yaml --system mu_law --seed 42
"""

import os
import sys
import json
import time
import argparse
import yaml
import math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from typing import Dict, List

# Add project root to path
PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_DIR)

from src.model import PhotonToSpikeSNN, MuLawBaseline
from src.dataset import create_data_loaders


def set_seed(seed: int):
    """Set all random seeds for reproducibility."""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    import random
    random.seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def get_theta_warmup_value(epoch: int, config: dict) -> float:
    """Linear warmup of theta from start to end over warmup_epochs."""
    warmup_cfg = config.get("theta_warmup", {})
    if not warmup_cfg.get("enabled", False):
        return warmup_cfg.get("end", 0.5)

    start = warmup_cfg.get("start", 0.3)
    end = warmup_cfg.get("end", 0.5)
    warmup_epochs = warmup_cfg.get("epochs", 3)

    if epoch >= warmup_epochs:
        return end
    else:
        # Linear interpolation
        alpha = epoch / warmup_epochs
        return start + alpha * (end - start)


def compute_grad_norms(model: nn.Module) -> Dict[str, float]:
    """Compute L2 gradient norm per layer group."""
    norms = {}
    for name, param in model.named_parameters():
        if param.requires_grad and param.grad is not None:
            norms[name] = param.grad.norm(2).item()
    return norms


def compute_layer_wise_grad_norms(model: nn.Module) -> Dict[str, float]:
    """Compute gradient norms grouped by layer (for monitoring)."""
    layer_groups = {}
    current_layer = None
    current_grads = []

    for name, param in model.named_parameters():
        if param.requires_grad and param.grad is not None:
            # Determine layer group
            parts = name.split(".")
            if "center_surround" in name:
                group = "center_surround"
            elif "sew_block1" in name:
                group = "sew_resnet_1"
            elif "sew_block2" in name:
                group = "sew_resnet_2"
            elif "transition" in name:
                group = "transition"
            elif "readout" in name:
                group = "readout"
            elif "classifier" in name:
                group = "classifier"
            elif "encoder" in name:
                group = "encoder"
            elif "lif" in name and ("tau" in name or "theta" in name):
                group = "lif_params"
            else:
                group = "other"

            if group not in layer_groups:
                layer_groups[group] = []
            layer_groups[group].append(param.grad.norm(2).item())

    # Average per group
    return {k: sum(v) / len(v) for k, v in layer_groups.items()}


def evaluate(model: nn.Module, loader, device: str) -> Dict:
    """Evaluate model on a data loader."""
    model.eval()
    all_logits = []
    all_labels = []
    all_features = []

    with torch.no_grad():
        for batch_idx, (data, labels) in enumerate(loader):
            data = data.to(device)
            labels = labels.to(device)
            logits, features = model(data)
            all_logits.append(logits.cpu())
            all_labels.append(labels.cpu())
            all_features.append(features.cpu())

    all_logits = torch.cat(all_logits)
    all_labels = torch.cat(all_labels)
    preds = all_logits.argmax(dim=1)
    acc = (preds == all_labels).float().mean().item()

    return {
        "top1_acc": acc,
        "num_samples": len(all_labels),
    }


def train_one_epoch(model: nn.Module, loader, optimizer: nn.Optimizer,
                   scheduler, device: str, epoch: int, config: dict,
                   grad_clip: float = 1.0) -> Dict:
    """Train for one epoch. Returns per-epoch metrics."""
    model.train()
    theta = get_theta_warmup_value(epoch, config)

    # Set theta warmup for SNN
    if hasattr(model, "set_theta_warmup"):
        model.set_theta_warmup(theta)

    losses = []
    all_grad_norms = []
    all_firing_rates = []
    all_saturation_rates = []
    correct = 0
    total = 0

    for batch_idx, (data, labels) in enumerate(loader):
        data = data.to(device)
        labels = labels.to(device)

        # Forward
        logits, features = model(data)
        loss = F.cross_entropy(logits, labels)

        # Backward
        optimizer.zero_grad()
        loss.backward()

        # Gradient clipping
        if grad_clip > 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)

        optimizer.step()

        # Metrics
        losses.append(loss.item())
        preds = logits.argmax(dim=1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

        # Gradient norms (per layer group)
        grad_norms = compute_layer_wise_grad_norms(model)
        all_grad_norms.append(grad_norms)

        # Firing rates (SNN only)
        if hasattr(model, "get_firing_rates"):
            fr = model.get_firing_rates()
            all_firing_rates.append(fr)

        # Saturation rates (SNN only)
        if hasattr(model, "get_saturation_rates"):
            sr = model.get_saturation_rates()
            all_saturation_rates.append(sr)

        if (batch_idx + 1) % 10 == 0:
            print(f"  Epoch {epoch} | Batch {batch_idx+1}/{len(loader)} | "
                  f"Loss: {loss.item():.4f} | Acc: {correct/total:.4f} | "
                  f"θ: {theta:.3f}")

    # Step scheduler
    if scheduler is not None:
        scheduler.step()

    # Aggregate epoch metrics
    avg_loss = sum(losses) / len(losses)
    train_acc = correct / total

    # Average gradient norms across batches
    avg_grad_norms = {}
    for key in all_grad_norms[0].keys() if all_grad_norms else []:
        values = [gn.get(key, 0) for gn in all_grad_norms]
        avg_grad_norms[key] = sum(values) / len(values) if values else 0

    # Average firing rates
    avg_firing_rates = {}
    if all_firing_rates:
        for key in all_firing_rates[0].keys():
            values = [fr.get(key, 0) for fr in all_firing_rates]
            avg_firing_rates[key] = sum(values) / len(values) if values else 0

    # Average saturation rates
    avg_saturation = {}
    if all_saturation_rates:
        for key in all_saturation_rates[0].keys():
            values = [sr.get(key, 0) for sr in all_saturation_rates]
            avg_saturation[key] = sum(values) / len(values) if values else 0

    # Learnable params (SNN only)
    learnable_params = {}
    if hasattr(model, "all_lifs"):
        for name, lif in model.all_lifs:
            learnable_params[f"{name}_tau"] = lif.tau.item()
            learnable_params[f"{name}_theta"] = lif.theta.item()

    return {
        "epoch": epoch,
        "avg_loss": avg_loss,
        "train_acc": train_acc,
        "theta": theta,
        "grad_norms": avg_grad_norms,
        "firing_rates": avg_firing_rates,
        "saturation_rates": avg_saturation,
        "learnable_params": learnable_params,
        "lr": optimizer.param_groups[0]["lr"],
    }


def save_results(model, test_metrics, epoch_metrics, config, system, seed,
                 output_path: str):
    """Save results in the standard JSON format matching ACCEPTANCE_CRITERIA.md."""

    # Compute pass/fail
    acc = test_metrics["top1_acc"]
    loss_curve = [m["avg_loss"] for m in epoch_metrics]

    # Check monotonic decrease (allowing noise)
    # At least 70% of consecutive pairs should be decreasing, AND final < initial
    if len(loss_curve) >= 2:
        decreasing_pairs = sum(1 for i in range(1, len(loss_curve))
                              if loss_curve[i] < loss_curve[i-1])
        pct_decreasing = decreasing_pairs / (len(loss_curve) - 1)
        loss_monotonic = pct_decreasing >= 0.7 and loss_curve[-1] < loss_curve[0]
    else:
        loss_monotonic = False

    # Check all gradient norms > 0
    grad_keys = [k for m in epoch_metrics for k in m.get("grad_norms", {})]
    all_grads_positive = all(
        m.get("grad_norms", {}).get(k, 0) > 0
        for m in epoch_metrics for k in m.get("grad_norms", {})
    ) if grad_keys else False

    # Check firing rates in [5%, 80%]
    firing_rates_all = [m.get("firing_rates", {}) for m in epoch_metrics]
    firing_in_range = True
    for fr in firing_rates_all:
        for key, val in fr.items():
            if val < 0.05 or val > 0.80:
                firing_in_range = False
                break

    # Check saturation < 30%
    sat_rates = [m.get("saturation_rates", {}) for m in epoch_metrics]
    sat_ok = all(
        val < 0.30 for sr in sat_rates for val in sr.values()
    ) if sat_rates else True

    results = {
        "stage": "phase0_pilot",
        "seed": seed,
        "system": system,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "metrics": {
            "top1_acc": {"value": acc},
            "loss_curve": {
                "first": loss_curve[0] if loss_curve else 0,
                "last": loss_curve[-1] if loss_curve else 0,
                "monotonic": loss_monotonic,
                "all_values": loss_curve,
            },
            "grad_norms": epoch_metrics[-1].get("grad_norms", {}),
            "firing_rates": epoch_metrics[-1].get("firing_rates", {}),
            "saturation_rates": epoch_metrics[-1].get("saturation_rates", {}),
            "learnable_params": epoch_metrics[-1].get("learnable_params", {}),
            "epoch_metrics": epoch_metrics,
        },
        "acceptance": {
            "P0-1": {"condition": "top1_acc >= 0.60", "value": acc, "pass": acc >= 0.60},
            "P0-2": {"condition": "loss_monotonic_decrease", "value": loss_monotonic, "pass": loss_monotonic},
            "P0-3": {"condition": "all_grad_norms > 0", "value": all_grads_positive, "pass": all_grads_positive},
            "P0-4": {"condition": "firing_rates in [0.05, 0.80]", "value": firing_in_range, "pass": firing_in_range},
            "P0-5": {"condition": "saturation_rate < 0.30", "value": sat_ok, "pass": sat_ok},
            "overall": "PASS" if all([
                acc >= 0.60, loss_monotonic, all_grads_positive, firing_in_range, sat_ok
            ]) else "FAIL",
        },
        "model_info": {
            "param_count": getattr(model, "param_count", 0),
            "T": getattr(model, "T", None) if hasattr(model, "T") else None,
        },
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_path}")
    print(f"Overall: {results['acceptance']['overall']}")

    return results


def main():
    parser = argparse.ArgumentParser(description="Phase 0 Pilot Training")
    parser.add_argument("--config", type=str, default="configs/config.yaml",
                        help="Path to config file")
    parser.add_argument("--system", type=str, default="snn",
                        choices=["snn", "mu_law"],
                        help="System to train: snn (System A) or mu_law (System B)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--data-dir", type=str, default=None,
                        help="Override data directory")
    parser.add_argument("--output-dir", type=str, default="results",
                        help="Output directory for results")
    args = parser.parse_args()

    # Load config
    with open(args.config) as f:
        config = yaml.safe_load(f)

    # Override data dir if specified
    if args.data_dir:
        config["data"]["data_dir"] = args.data_dir

    # Set seed
    set_seed(args.seed)

    # Device
    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    print(f"Device: {device}")

    # Data loaders
    loaders = create_data_loaders(config)

    # Model
    if args.system == "snn":
        model = PhotonToSpikeSNN(config).to(device)
        print(f"SNN model parameters: {model.param_count:,}")
    else:
        model = MuLawBaseline(config).to(device)
        print(f"μ-law baseline parameters: {model.param_count:,}")

    # Optimizer
    train_cfg = config["training"]
    optimizer = AdamW(
        model.parameters(),
        lr=train_cfg["lr"],
        weight_decay=train_cfg["weight_decay"],
    )

    # Scheduler
    scheduler = CosineAnnealingLR(
        optimizer, T_max=train_cfg["epochs"], eta_min=1e-6,
    )

    # Training loop
    epoch_metrics = []
    for epoch in range(train_cfg["epochs"]):
        print(f"\n=== Epoch {epoch+1}/{train_cfg['epochs']} ===")

        metrics = train_one_epoch(
            model=model,
            loader=loaders["train"],
            optimizer=optimizer,
            scheduler=scheduler,
            device=device,
            epoch=epoch,
            config=config,
            grad_clip=train_cfg["grad_clip"],
        )
        epoch_metrics.append(metrics)

        # Validation
        val_metrics = evaluate(model, loaders["val"], device)
        print(f"  Val Top-1 Acc: {val_metrics['top1_acc']:.4f}")

        # Print key metrics
        print(f"  Loss: {metrics['avg_loss']:.4f} | "
              f"Train Acc: {metrics['train_acc']:.4f} | "
              f"LR: {metrics['lr']:.6f}")
        if metrics.get("firing_rates"):
            fr_str = " | ".join(f"{k}: {v:.3f}" for k, v in metrics["firing_rates"].items())
            print(f"  Firing rates: {fr_str}")
        if metrics.get("grad_norms"):
            gn_str = " | ".join(f"{k}: {v:.6f}" for k, v in metrics["grad_norms"].items())
            print(f"  Grad norms: {gn_str}")
        if metrics.get("learnable_params"):
            lp_str = " | ".join(f"{k}: {v:.4f}" for k, v in metrics["learnable_params"].items())
            print(f"  Learnable params: {lp_str}")

    # Final test evaluation
    print("\n=== Final Test Evaluation ===")
    test_metrics = evaluate(model, loaders["test"], device)
    print(f"Test Top-1 Acc: {test_metrics['top1_acc']:.4f}")

    # Save results
    output_path = os.path.join(
        args.output_dir,
        f"phase0_pilot_seed{args.seed}_{args.system}_results.json"
    )
    save_results(
        model=model,
        test_metrics=test_metrics,
        epoch_metrics=epoch_metrics,
        config=config,
        system=args.system,
        seed=args.seed,
        output_path=output_path,
    )


if __name__ == "__main__":
    main()
