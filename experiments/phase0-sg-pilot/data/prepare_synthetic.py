"""
Synthetic RAW data preparation for Phase 0 pilot (SG convergence gate).

**Substitution note (2026-08-27):** The Plan specifies LOD (LIS dataset) for
Phase 0. LIS is hosted exclusively on Google Drive / Baidu Drive, both of which
are unreachable from this machine. Phase 0's core question is *SG convergence
through the SNN frontend*, which is dataset-agnostic. This script generates
synthetic RAW data via the Unprocessing pipeline (Brooks 2019) — the same
pipeline the Plan already requires for the 10x data expansion in M3 — applied
to imagenette2-320 (HuggingFace-hosted).

Before M2/M3 (real detection experiments on LOD), re-run Phase 0 on real LIS
when a Google-Drive-capable machine is available.

Pipeline per image:
  1. Load sRGB image [0,1]
  2. Invert gamma: linear = srgb^2.2
  3. Invert color correction: linear RGB -> camera raw RGB (inverse of
     camera->sRGB color matrix; we use a fixed typical matrix)
  4. Low-light scaling: multiply by exposure gain < 1 (simulates dark)
  5. Shot noise: Poisson on photon counts
  6. Add black level, quantize to 12-bit
  7. Mosaic to RGGB Bayer pattern
  8. Save as .npy + meta.json (black_level, white_level)

Split: 80/10/10 stratified, 8 classes (imagenette subset).
"""

import os
import sys
import json
import argparse
import random
import numpy as np
from pathlib import Path
from collections import defaultdict

from PIL import Image

# ---------------------------------------------------------------------------
# Configuration — frozen per R5 (split 80/10/10)
# ---------------------------------------------------------------------------
EXPECTED_SPLIT = [0.8, 0.1, 0.1]

# 8 classes picked from imagenette's 10 (closest to LOD's 8-class setup)
IMAGENETTE_CLASSES = [
    "n01440764",  # tench
    "n02102040",  # English springer
    "n02979186",  # cassette player
    "n03000684",  # chain saw
    "n03028079",  # church
    "n03394916",  # French horn
    "n03417042",  # garbage truck
    "n03425413",  # gas pump
]
# Excluded: golf ball, parachute

CLASS_NAMES = [
    "tench", "springer", "cassette", "chainsaw",
    "church", "horn", "garbage_truck", "gas_pump",
]

# Typical camera->sRGB color correction matrix (Canon-like, from Brooks 2019)
# sRGB = CCM @ rawRGB  =>  rawRGB = inv(CCM) @ sRGB
CCM = np.array([
    [1.8435, -0.6456, -0.1978],
    [-0.5397, 1.8488, -0.3091],
    [-0.1797, -0.6668, 1.8465],
], dtype=np.float64)
CCM_INV = np.linalg.inv(CCM)

BLACK_LEVEL = 200.0   # 12-bit
WHITE_LEVEL = 4095.0
BIT_DEPTH = 12
DARK_GAIN_RANGE = (0.05, 0.5)  # simulated low-light exposure gain


def srgb_to_linear(srgb: np.ndarray) -> np.ndarray:
    """Invert sRGB gamma encoding."""
    return np.power(np.clip(srgb, 0.0, 1.0), 2.2)


def rgb_to_raw_rgb(linear_rgb: np.ndarray) -> np.ndarray:
    """Invert color correction: linear sRGB -> camera native RGB."""
    h, w, _ = linear_rgb.shape
    flat = linear_rgb.reshape(-1, 3)
    raw_rgb = flat @ CCM_INV.T
    raw_rgb = np.clip(raw_rgb, 0.0, None)
    return raw_rgb.reshape(h, w, 3)


def mosaic_bayer(raw_rgb: np.ndarray) -> np.ndarray:
    """Sample RGGB Bayer mosaic from 3-channel raw RGB. Returns [H, W]."""
    h, w, _ = raw_rgb.shape
    mos = np.zeros((h, w), dtype=np.float32)
    mos[0::2, 0::2] = raw_rgb[0::2, 0::2, 0]  # R
    mos[0::2, 1::2] = raw_rgb[0::2, 1::2, 1]  # G1
    mos[1::2, 0::2] = raw_rgb[1::2, 0::2, 1]  # G2
    mos[1::2, 1::2] = raw_rgb[1::2, 1::2, 2]  # B
    return mos


def add_shot_noise(photon_counts: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Poisson shot noise on photon counts."""
    return rng.poisson(photon_counts).astype(np.float32)


def unprocess_image(img: Image.Image, rng: np.random.Generator,
                    dark: bool = True) -> tuple:
    """Full unprocessing: sRGB PIL image -> Bayer RAW float32 [H, W]."""
    # 1. Load and normalize
    arr = np.asarray(img.convert("RGB"), dtype=np.float64) / 255.0

    # 2. Invert gamma
    linear = srgb_to_linear(arr)

    # 3. Invert color correction
    raw_rgb = rgb_to_raw_rgb(linear)

    # 4. Dark scaling (simulate low-light exposure)
    if dark:
        gain = rng.uniform(*DARK_GAIN_RANGE)
    else:
        gain = 1.0
    raw_rgb = raw_rgb * gain

    # 5. Shot noise (Poisson on photon counts, then rescale to 12-bit)
    #    Map to photon counts: scale up so Poisson is meaningful
    max_photons = WHITE_LEVEL - BLACK_LEVEL
    photon_counts = raw_rgb * max_photons
    noisy = add_shot_noise(np.clip(photon_counts, 0, None), rng)

    # 6. Add black level, quantize
    raw_12bit = noisy + BLACK_LEVEL
    raw_12bit = np.clip(np.round(raw_12bit), 0, WHITE_LEVEL)

    # 7. Mosaic to Bayer RGGB
    bayer = mosaic_bayer(raw_12bit.astype(np.float32))

    meta = {
        "black_level": BLACK_LEVEL,
        "white_level": WHITE_LEVEL,
        "bit_depth": BIT_DEPTH,
        "gain": gain,
        "shape": list(bayer.shape),
        "dtype": "float32",
    }
    return bayer, meta


def download_imagenette(target_dir: str) -> str:
    """Download imagenette2-320 via HuggingFace hub."""
    from huggingface_hub import snapshot_download
    path = snapshot_download(
        repo_id="johnowhitaker/imagenette2-320",
        repo_type="dataset",
        local_dir=target_dir,
    )
    return path


def load_parquet_rows(source_dir: str) -> list:
    """Load (image_bytes, label) rows from the HF parquet download."""
    import pyarrow.parquet as pq
    parquet_path = os.path.join(source_dir, "data", "train-00000-of-00001.parquet")
    if not os.path.exists(parquet_path):
        # search for any parquet under source_dir
        for root, _, files in os.walk(source_dir):
            for f in files:
                if f.endswith(".parquet"):
                    parquet_path = os.path.join(root, f)
                    break
    if not os.path.exists(parquet_path):
        raise FileNotFoundError(f"No parquet file found under {source_dir}")

    table = pq.read_table(parquet_path)
    rows = []
    for rec in table.to_pylist():
        rows.append((rec["image"]["bytes"], rec["label"]))
    return rows


def main():
    parser = argparse.ArgumentParser(description="Prepare synthetic RAW dataset")
    parser.add_argument("--data-dir", type=str, default="data/SynRAW",
                        help="Output data directory")
    parser.add_argument("--source-dir", type=str, default="data/imagenette",
                        help="imagenette source directory")
    parser.add_argument("--download", action="store_true",
                        help="Download imagenette from HuggingFace")
    parser.add_argument("--split", type=float, nargs=3, default=[0.8, 0.1, 0.1],
                        help="FIXED at 80/10/10 per R5")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--dark", type=int, default=1,
                        help="1=simulate low-light (default), 0=normal light")
    args = parser.parse_args()

    # R5 enforcement
    if args.split != EXPECTED_SPLIT:
        print(f"ERROR: Data split must be {EXPECTED_SPLIT} (Red Line R5). Got {args.split}")
        sys.exit(1)

    # Download
    if args.download:
        print("Downloading imagenette2-320 from HuggingFace...")
        download_imagenette(args.source_dir)

    # Load parquet rows: (image_bytes, label)
    print(f"Loading parquet from {args.source_dir}...")
    rows = load_parquet_rows(args.source_dir)
    print(f"Total rows: {len(rows)}")

    # Keep first 8 classes (labels 0-7); exclude golf ball (8) and parachute (9)
    rows = [(b, l) for (b, l) in rows if l < len(CLASS_NAMES)]
    print(f"Rows after 8-class filter: {len(rows)}")

    # Stratified split 80/10/10
    rng = random.Random(args.seed)
    by_class = defaultdict(list)
    for b, l in rows:
        by_class[l].append(b)
    splits = {"train": [], "val": [], "test": []}
    for label, imgs in by_class.items():
        imgs = list(imgs)
        rng.shuffle(imgs)
        n = len(imgs)
        n_train = int(n * EXPECTED_SPLIT[0])
        n_val = int(n * EXPECTED_SPLIT[1])
        splits["train"].extend((b, label) for b in imgs[:n_train])
        splits["val"].extend((b, label) for b in imgs[n_train:n_train + n_val])
        splits["test"].extend((b, label) for b in imgs[n_train + n_val:])
    for label, imgs in by_class.items():
        print(f"  class {label} ({CLASS_NAMES[label]}): {len(imgs)}")

    # Process
    np_rng = np.random.default_rng(args.seed)
    data_dir = args.data_dir
    counts = defaultdict(int)
    for split_name, split_rows in splits.items():
        for i, (img_bytes, label) in enumerate(split_rows):
            cls_name = CLASS_NAMES[label]
            split_dir = os.path.join(data_dir, split_name, cls_name)
            os.makedirs(split_dir, exist_ok=True)

            out_name = f"{split_name}_{i:06d}"
            npy_path = os.path.join(split_dir, f"{out_name}_raw.npy")
            meta_path = os.path.join(split_dir, f"{out_name}_meta.json")

            if os.path.exists(npy_path):
                counts[split_name] += 1
                continue

            try:
                import io
                img = Image.open(io.BytesIO(img_bytes))
                bayer, meta = unprocess_image(img, np_rng, dark=bool(args.dark))
                np.save(npy_path, bayer)
                with open(meta_path, "w") as f:
                    json.dump(meta, f, indent=2)
                counts[split_name] += 1
            except Exception as e:
                print(f"  WARN: failed idx {i}: {e}")
                continue

        print(f"{split_name}: {counts[split_name]} images")

    # READY marker
    with open(os.path.join(data_dir, "READY"), "w") as f:
        f.write(json.dumps({
            "source": "imagenette2-320 + Unprocessing (Brooks 2019)",
            "substitution_reason": "LIS/LOD unreachable (Google Drive/Baidu blocked)",
            "split": EXPECTED_SPLIT,
            "classes": CLASS_NAMES,
            "dark": bool(args.dark),
            "seed": args.seed,
        }, indent=2))
    print(f"\nREADY marker written to {os.path.join(data_dir, 'READY')}")


if __name__ == "__main__":
    main()
