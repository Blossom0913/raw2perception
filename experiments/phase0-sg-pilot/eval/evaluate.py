"""
Standalone evaluation script for Phase 0 pilot.

Loads a trained checkpoint, runs evaluation on test set,
computes all metrics from ACCEPTANCE_CRITERIA.md, and outputs results JSON.

Usage:
    python eval/evaluate.py --checkpoint checkpoints/best.pt --system snn --seed 42
    python eval/evaluate.py --results-dir results/  # Aggregate all seeds
"""

import os
import sys
import json
import argparse
import yaml
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, List

# Add project root to path
PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_DIR)

from src.model import PhotonToSpikeSNN, MuLawBaseline
from src.dataset import create_data_loaders


def bootstrap_ci(values: list, n_bootstrap: int = 1000, ci: float = 0.95) -> Dict:
    """Compute bootstrap confidence interval."""
    if not values:
        return {"mean": 0, "ci_lower": 0, "ci_upper": 0}
    arr = np.array(values)
    n = len(arr)
    boot_means = []
    for _ in range(n_bootstrap):
        idx = np.random.choice(n, size=n, replace=True)
        boot_means.append(arr[idx].mean())
    boot_means = np.array(boot_means)
    alpha = (1 - ci) / 2
    return {
        "mean": float(arr.mean()),
        "ci_lower": float(np.percentile(boot_means, alpha * 100)),
        "ci_upper": float(np.percentile(boot_means, (1 - alpha) * 100)),
    }


def evaluate_model(model: nn.Module, loader, device: str) -> Dict:
    """Run full evaluation on a data loader."""
    model.eval()
    all_preds = []
    all_labels = []
    all_features = []
    all_logits = []

    with torch.no_grad():
        for data, labels in loader:
            data = data.to(device)
            labels = labels.to(device)
            logits, features = model(data)
            all_preds.append(logits.argmax(dim=1).cpu())
            all_labels.append(labels.cpu())
            all_features.append(features.cpu())
            all_logits.append(logits.cpu())

    all_preds = torch.cat(all_preds)
    all_labels = torch.cat(all_labels)
    all_logits = torch.cat(all_logits)

    # Top-1 accuracy
    top1_acc = (all_preds == all_labels).float().mean().item()

    # Per-class accuracy
    num_classes = all_labels.max().item() + 1
    per_class_acc = {}
    for c in range(num_classes):
        mask = all_labels == c
        if mask.sum() > 0:
            per_class_acc[c] = (all_preds[mask] == all_labels[mask]).float().mean().item()

    # Bootstrap CI for accuracy
    correct = (all_preds == all_labels).float().numpy()
    acc_ci = bootstrap_ci(correct.tolist())

    return {
        "top1_acc": {
            "value": top1_acc,
            "ci_lower": acc_ci["ci_lower"],
            "ci_upper": acc_ci["ci_upper"],
        },
        "per_class_acc": per_class_acc,
        "num_samples": len(all_labels),
    }


def aggregate_seeds(results_dir: str, system: str = "snn") -> Dict:
    """Aggregate results across seeds for final acceptance check."""
    seed_results = []
    for fname in sorted(os.listdir(results_dir)):
        if f"{system}" in fname and fname.endswith(".json"):
            with open(os.path.join(results_dir, fname)) as f:
                seed_results.append(json.load(f))

    if not seed_results:
        return {"error": "No seed results found"}

    # Collect top-1 accs
    accs = [r["metrics"]["top1_acc"]["value"] for r in seed_results]
    mean_acc = np.mean(accs)
    std_acc = np.std(accs)

    # Check all acceptance criteria across seeds
    all_pass = True
    criteria = {}
    for key in seed_results[0]["acceptance"]:
        if key == "overall":
            continue
        # All seeds must pass
        all_seeds_pass = all(r["acceptance"].get(key, {}).get("pass", False) for r in seed_results)
        criteria[key] = {
            "condition": seed_results[0]["acceptance"][key]["condition"],
            "per_seed": [r["acceptance"].get(key, {}).get("pass", False) for r in seed_results],
            "overall_pass": all_seeds_pass,
        }
        if not all_seeds_pass:
            all_pass = False

    # Overall
    criteria["overall"] = "PASS" if all_pass else "FAIL"

    return {
        "stage": "phase0_pilot_aggregated",
        "system": system,
        "num_seeds": len(seed_results),
        "mean_top1_acc": mean_acc,
        "std_top1_acc": std_acc,
        "per_seed_accs": accs,
        "acceptance": criteria,
    }


def main():
    parser = argparse.ArgumentParser(description="Phase 0 Pilot Evaluation")
    parser.add_argument("--checkpoint", type=str, default=None,
                        help="Path to model checkpoint")
    parser.add_argument("--config", type=str, default="configs/config.yaml",
                        help="Path to config file")
    parser.add_argument("--system", type=str, default="snn",
                        choices=["snn", "mu_law"])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--results-dir", type=str, default=None,
                        help="Aggregate results across seeds")
    parser.add_argument("--output", type=str, default=None,
                        help="Output path for results JSON")
    parser.add_argument("--data-dir", type=str, default=None)
    args = parser.parse_args()

    # Aggregate mode
    if args.results_dir:
        agg = aggregate_seeds(args.results_dir, args.system)
        output_path = args.output or os.path.join(
            args.results_dir, f"phase0_pilot_aggregated_{args.system}.json"
        )
        with open(output_path, "w") as f:
            json.dump(agg, f, indent=2)
        print(f"\nAggregated results ({args.system}):")
        print(f"  Mean Top-1 Acc: {agg['mean_top1_acc']:.4f} ± {agg['std_top1_acc']:.4f}")
        print(f"  Overall: {agg['acceptance']['overall']}")
        for key, val in agg["acceptance"].items():
            if key != "overall":
                print(f"  {key}: {val['overall_pass']}")
        return

    # Single model evaluation
    if not args.checkpoint:
        print("Error: --checkpoint required for single model evaluation")
        return

    # Load config
    with open(args.config) as f:
        config = yaml.safe_load(f)
    if args.data_dir:
        config["data"]["data_dir"] = args.data_dir

    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"

    # Load model
    if args.system == "snn":
        model = PhotonToSpikeSNN(config).to(device)
    else:
        model = MuLawBaseline(config).to(device)

    checkpoint = torch.load(args.checkpoint, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])
    print(f"Loaded checkpoint from {args.checkpoint}")

    # Data loaders
    loaders = create_data_loaders(config)

    # Evaluate
    metrics = evaluate_model(model, loaders["test"], device)

    print(f"\n=== Evaluation Results ===")
    print(f"  Top-1 Acc: {metrics['top1_acc']['value']:.4f} "
          f"[{metrics['top1_acc']['ci_lower']:.4f}, {metrics['top1_acc']['ci_upper']:.4f}]")
    print(f"  Per-class: {metrics['per_class_acc']}")

    # Save results
    output_path = args.output or f"results/phase0_pilot_seed{args.seed}_{args.system}_eval.json"
    with open(output_path, "w") as f:
        json.dump({
            "stage": "phase0_pilot_eval",
            "system": args.system,
            "seed": args.seed,
            "metrics": metrics,
        }, f, indent=2)
    print(f"\nSaved to {output_path}")


if __name__ == "__main__":
    main()
