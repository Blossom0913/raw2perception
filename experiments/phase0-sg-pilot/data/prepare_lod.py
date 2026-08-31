"""
LOD (Low-light Object Detection) real-data preparation for Phase 0 re-run.

**Data provenance (2026-08-29):**
  Source: LOD dataset, "Crafting Object Detection in Very Low Light", BMVC 2021
  (Hong, Wei, Chen, Fu). Downloaded RAW_Dark.zip (2230 short-exposure
  low-light images) + RAW-dark-Annotations(raw_version).zip (2230 VOC XMLs)
  from the official Baidu Drive links.

**Format reality check (verified on this machine):**
  The "RAW-dark (raw_version)" PNGs are NOT Bayer RAW — they are 8-bit
  demosaiced RGB, 1200x800 (PIL mode RGB, uint8), dark linear-ish domain with
  real low-light noise preserved (adjacent-pixel diffs ~21-24/255; up to 51%
  of pixels near-black in darkest scenes). The true camera CR2 files live in
  the much larger `all_raw` package (~200GB+, impractical locally; defer to
  GPU server).

**What this script does (deviation from original Plan, recorded here):**
  1. Parse VOC XML annotations -> dominant class per image (largest bbox area)
  2. Stratified 80/10/10 split, seed 42 (frozen per Red Line R5)
  3. Re-mosaic each RGB image to a single-channel RGGB Bayer pattern by CFA
     sampling (R at (0,0) mod 2, G on the diagonal, B at (1,1) mod 2) — this
     approximates the sensor Bayer output from the demosaiced 8-bit data and
     preserves the photon-to-spike pipeline's 4-channel RGGB input contract
     with ZERO model/dataset code changes.
  4. Save uint8 .npy [H, W] + meta.json (black_level=0, white_level=255,
     source="LOD RAW_Dark 8-bit demosaiced, re-mosaicked")

Output structure (consumed by src/dataset.py LODRawDataset):
  data/LOD/{train,val,test}/{class_name}/{stem}_raw.npy + {stem}_meta.json

Usage:
  python data/prepare_lod.py \
      --raw-dir data/LOD/RAW_Dark \
      --ann-dir "data/LOD/RAW-dark-Annotations(raw_version)" \
      --out-dir data/LOD
"""

import os
import sys
import json
import argparse
import random
import xml.etree.ElementTree as ET
from collections import defaultdict

import numpy as np
from PIL import Image

# ---------------------------------------------------------------------------
# Configuration — frozen per R5 (split 80/10/10)
# ---------------------------------------------------------------------------
EXPECTED_SPLIT = [0.8, 0.1, 0.1]

# LOD ground-truth object classes (from XML <name> fields, 8 classes)
LOD_CLASSES = [
    "bicycle", "bottle", "bus", "car",
    "chair", "diningtable", "motorbike", "tvmonitor",
]


def parse_dominant_class(xml_path: str):
    """Parse VOC XML; return (dominant_class, total_area) where dominant is
    the class with the largest summed bbox area."""
    tree = ET.parse(xml_path)
    root = tree.getroot()

    class_areas = defaultdict(float)
    n_objects = 0
    for obj in root.findall("object"):
        name = obj.find("name").text.strip()
        bnd = obj.find("bndbox")
        xmin = float(bnd.find("xmin").text)
        ymin = float(bnd.find("ymin").text)
        xmax = float(bnd.find("xmax").text)
        ymax = float(bnd.find("ymax").text)
        area = max(0.0, xmax - xmin) * max(0.0, ymax - ymin)
        class_areas[name] += area
        n_objects += 1

    if not class_areas:
        return None, 0, 0

    dominant = max(class_areas, key=class_areas.get)
    return dominant, class_areas[dominant], n_objects


def remosaic_rggb(rgb: np.ndarray) -> np.ndarray:
    """Re-mosaic RGB [H, W, 3] to single-channel Bayer RGGB [H, W].

    CFA sampling: R at even rows/cols, G on the checkerboard, B at odd
    rows/cols (standard RGGB). H/W cropped to even.
    """
    H, W, _ = rgb.shape
    H_even, W_even = H - (H % 2), W - (W % 2)
    rgb = rgb[:H_even, :W_even]

    mosaic = np.zeros((H_even, W_even), dtype=rgb.dtype)
    mosaic[0::2, 0::2] = rgb[0::2, 0::2, 0]  # R
    mosaic[0::2, 1::2] = rgb[0::2, 1::2, 1]  # G1
    mosaic[1::2, 0::2] = rgb[1::2, 0::2, 1]  # G2
    mosaic[1::2, 1::2] = rgb[1::2, 1::2, 2]  # B
    return mosaic


def main():
    parser = argparse.ArgumentParser(description="Prepare LOD real data for Phase 0")
    parser.add_argument("--raw-dir", type=str, default="data/LOD/RAW_Dark")
    parser.add_argument("--ann-dir", type=str,
                        default="data/LOD/RAW-dark-Annotations(raw_version)")
    parser.add_argument("--out-dir", type=str, default="data/LOD")
    parser.add_argument("--split", type=float, nargs=3, default=[0.8, 0.1, 0.1],
                        help="Train/val/test ratios (FIXED at 80/10/10 — R5)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.split != EXPECTED_SPLIT:
        print(f"ERROR: Data split must be {EXPECTED_SPLIT} (Red Line R5). Got {args.split}")
        sys.exit(1)

    random.seed(args.seed)

    # ------------------------------------------------------------------
    # 1. Parse all annotations -> image -> dominant class
    # ------------------------------------------------------------------
    ann_files = sorted(f for f in os.listdir(args.ann_dir) if f.endswith(".xml"))
    print(f"Found {len(ann_files)} annotation XMLs")

    image_class = {}   # stem -> dominant class
    skipped_no_obj = 0
    skipped_unknown = 0
    for af in ann_files:
        stem = af[:-4]  # strip .xml
        dom, _, n_obj = parse_dominant_class(os.path.join(args.ann_dir, af))
        if dom is None or n_obj == 0:
            skipped_no_obj += 1
            continue
        if dom not in LOD_CLASSES:
            skipped_unknown += 1
            continue
        image_class[stem] = dom

    print(f"Images with valid dominant class: {len(image_class)} "
          f"(skipped: no-object={skipped_no_obj}, unknown-class={skipped_unknown})")

    # Class distribution
    dist = defaultdict(int)
    for c in image_class.values():
        dist[c] += 1
    print("Dominant-class distribution:")
    for c in sorted(dist, key=dist.get, reverse=True):
        print(f"  {c:12s}: {dist[c]}")

    # ------------------------------------------------------------------
    # 2. Stratified 80/10/10 split (seed 42, frozen)
    # ------------------------------------------------------------------
    by_class = defaultdict(list)
    for stem, c in image_class.items():
        by_class[c].append(stem)

    splits = {"train": [], "val": [], "test": []}
    for c in LOD_CLASSES:
        stems = sorted(by_class.get(c, []))
        random.shuffle(stems)
        n = len(stems)
        n_train = int(n * args.split[0])
        n_val = int(n * args.split[1])
        splits["train"].extend(stems[:n_train])
        splits["val"].extend(stems[n_train:n_train + n_val])
        splits["test"].extend(stems[n_train + n_val:])

    print(f"Split sizes: train={len(splits['train'])}, "
          f"val={len(splits['val'])}, test={len(splits['test'])}")

    # ------------------------------------------------------------------
    # 3. Re-mosaic + save
    # ------------------------------------------------------------------
    for split_name, stems in splits.items():
        split_dir = os.path.join(args.out_dir, split_name)
        os.makedirs(split_dir, exist_ok=True)
        n_saved = 0
        for stem in stems:
            cls = image_class[stem]
            cls_dir = os.path.join(split_dir, cls)
            os.makedirs(cls_dir, exist_ok=True)

            npy_path = os.path.join(cls_dir, f"{stem}_raw.npy")
            meta_path = os.path.join(cls_dir, f"{stem}_meta.json")
            if os.path.exists(npy_path) and os.path.exists(meta_path):
                n_saved += 1
                continue

            png_path = os.path.join(args.raw_dir, f"{stem}.png")
            if not os.path.exists(png_path):
                print(f"  WARN: missing PNG for {stem}, skipped")
                continue

            rgb = np.array(Image.open(png_path))  # [H, W, 3] uint8
            mosaic = remosaic_rggb(rgb)           # [H, W] uint8

            np.save(npy_path, mosaic)
            meta = {
                "source": "LOD RAW_Dark (BMVC2021) 8-bit demosaiced, re-mosaicked RGGB",
                "black_level": 0.0,
                "white_level": 255.0,
                "iso": None,
                "shape": list(mosaic.shape),
                "dtype": "uint8",
                "dominant_class": cls,
            }
            with open(meta_path, "w") as f:
                json.dump(meta, f, indent=2)
            n_saved += 1

        print(f"{split_name}: {n_saved} images saved")

    # ------------------------------------------------------------------
    # 4. READY marker
    # ------------------------------------------------------------------
    with open(os.path.join(args.out_dir, "READY"), "w") as f:
        f.write("LOD RAW_Dark re-mosaicked, prepared 2026-08-29\n")
    print("\n✅ LOD preparation complete")


if __name__ == "__main__":
    main()
