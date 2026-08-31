"""
Phase 1 detection data preparation: build detection annotation index for LOD RAW_Dark.

**Split policy (Red Line R5):** the 80/10/10 split is INHERITED from the frozen
Phase 0 split — we enumerate each split's membership from the already-prepared
phase0 directory `data/LOD/{split}/{class}/{stem}_raw.npy`. No re-splitting.

**Annotations:** full VOC XML boxes (all objects, all LOD classes) from
`RAW-dark-Annotations(raw_version)/{stem}.xml`. Boxes are stored in ORIGINAL
image pixel coords (1200x800, VOC 1-indexed converted to 0-indexed xyxy).
Scaling to the 128x128 model input happens in src/dataset.py.

Output: data/det_index_{train,val,test}.json
  {"classes": [...], "samples": [{"npy": <abs path>, "stem": ..., "boxes": [[cls_idx, xmin, ymin, xmax, ymax], ...], "difficult": [0/1, ...]}]}

Usage:
  python data/prepare_det.py \
      --phase0-data ../phase0-sg-pilot/data/LOD \
      --ann-dir ../phase0-sg-pilot/data/LOD/RAW-dark-Annotations(raw_version) \
      --out-dir data
"""

import os
import sys
import json
import argparse
import glob
import xml.etree.ElementTree as ET
from collections import defaultdict

LOD_CLASSES = [
    "bicycle", "bottle", "bus", "car",
    "chair", "diningtable", "motorbike", "tvmonitor",
]


def parse_boxes(xml_path: str):
    """Parse VOC XML; return (boxes, difficults) with 0-indexed xyxy coords.

    boxes: [[cls_idx, xmin, ymin, xmax, ymax], ...]
    difficults: [0/1, ...] parallel to boxes
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()
    size = root.find("size")
    W = float(size.find("width").text)
    H = float(size.find("height").text)

    boxes, difficults = [], []
    for obj in root.findall("object"):
        name = obj.find("name").text.strip()
        if name not in LOD_CLASSES:
            continue
        difficult = int(obj.find("difficult").text) if obj.find("difficult") is not None else 0
        bnd = obj.find("bndbox")
        # VOC coords are 1-indexed; convert to 0-indexed and clamp
        xmin = max(0.0, float(bnd.find("xmin").text) - 1.0)
        ymin = max(0.0, float(bnd.find("ymin").text) - 1.0)
        xmax = min(W, float(bnd.find("xmax").text))
        ymax = min(H, float(bnd.find("ymax").text))
        if xmax - xmin <= 1.0 or ymax - ymin <= 1.0:
            continue
        boxes.append([LOD_CLASSES.index(name), xmin, ymin, xmax, ymax])
        difficults.append(difficult)
    return boxes, difficults


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase0-data", type=str,
                        default="../phase0-sg-pilot/data/LOD")
    parser.add_argument("--ann-dir", type=str,
                        default="../phase0-sg-pilot/data/LOD/RAW-dark-Annotations(raw_version)")
    parser.add_argument("--out-dir", type=str, default="data")
    args = parser.parse_args()

    phase0_data = os.path.abspath(args.phase0_data)
    ann_dir = os.path.abspath(args.ann_dir)

    total_boxes = 0
    no_ann = 0
    for split in ["train", "val", "test"]:
        split_dir = os.path.join(phase0_data, split)
        npys = sorted(glob.glob(os.path.join(split_dir, "*", "*_raw.npy")))
        samples = []
        for npy_path in npys:
            stem = os.path.basename(npy_path).replace("_raw.npy", "")
            xml_path = os.path.join(ann_dir, f"{stem}.xml")
            if not os.path.exists(xml_path):
                no_ann += 1
                continue
            boxes, difficults = parse_boxes(xml_path)
            if not boxes:
                no_ann += 1
                continue
            samples.append({
                "npy": npy_path,
                "stem": stem,
                "boxes": boxes,
                "difficult": difficults,
            })
            total_boxes += len(boxes)

        out_path = os.path.join(args.out_dir, f"det_index_{split}.json")
        with open(out_path, "w") as f:
            json.dump({"classes": LOD_CLASSES, "samples": samples}, f)
        # Per-class box count for this split
        cls_boxes = defaultdict(int)
        for s in samples:
            for b in s["boxes"]:
                cls_boxes[LOD_CLASSES[b[0]]] += 1
        dist = ", ".join(f"{c}:{cls_boxes[c]}" for c in LOD_CLASSES)
        print(f"{split}: {len(samples)} images | boxes {dist}")

    with open(os.path.join(args.out_dir, "READY"), "w") as f:
        f.write("phase1 detection index built from frozen phase0 split\n")
    print(f"\nTotal boxes: {total_boxes}, images without usable annotation: {no_ann}")
    print("OK: detection index complete")


if __name__ == "__main__":
    main()
