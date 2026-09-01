"""
Detection dataset for Phase 1 pilot (LOD RAW_Dark, 128x128).

Loads packed RGGB .npy produced by phase0 prepare, resizes the FULL image to
input_size (128x128), scales boxes accordingly. Photometric augmentation
(gain, black-level jitter) + horizontal flip (boxes flipped too).

No random spatial crop — full-image resize keeps all objects (deviation from
phase0 classification aug, recorded in ACCEPTANCE_CRITERIA.md).
"""

import os
import json
import random
import numpy as np
import torch
from PIL import Image
from torch.utils.data import Dataset


class LODRawDetDataset(Dataset):
    """LOD RAW detection dataset.

    Yields:
        img:  [4, H, W] float32, per-image per-channel max-normalized (train:
              post-augmentation, clipped at 0)
        boxes: [N, 5] float32 (cls_idx, xmin, ymin, xmax, ymax) in input coords
        difficult: [N] float32 (1 = ignored in eval)
    """

    def __init__(self, index_path: str, input_size=(128, 128),
                 augment: bool = True, gain_range=(0.5, 2.0), bl_jitter=2.0):
        with open(index_path) as f:
            data = json.load(f)
        self.classes = data["classes"]
        self.samples = data["samples"]
        self.input_size = input_size
        self.augment = augment
        self.gain_range = gain_range
        self.bl_jitter = bl_jitter

    def __len__(self):
        return len(self.samples)

    def _load_raw(self, path):
        raw = np.load(path)  # [H, W] uint8 mosaiced
        if raw.ndim == 3:
            raw = raw.squeeze(-1)
        H, W = raw.shape
        H_even, W_even = H - (H % 2), W - (W % 2)
        raw = raw[:H_even, :W_even]
        packed = np.zeros((4, H_even // 2, W_even // 2), dtype=np.float32)
        packed[0] = raw[0::2, 0::2]  # R
        packed[1] = raw[0::2, 1::2]  # G1
        packed[2] = raw[1::2, 0::2]  # G2
        packed[3] = raw[1::2, 1::2]  # B
        return packed

    def __getitem__(self, idx):
        s = self.samples[idx]
        packed = self._load_raw(s["npy"])  # [4, h, w] float32 (0..255)
        _, h, w = packed.shape

        ih, iw = self.input_size
        # Box scale: XML coords are in ORIGINAL image space (2x packed size,
        # since Bayer packing halves resolution); packed is then resized to
        # input_size. Net factor: x * (iw / w) / 2 == x * (iw / (2w)).
        sx = iw / w
        sy = ih / h
        boxes = []
        for b in s["boxes"]:
            cls, xmin, ymin, xmax, ymax = b
            xmin, xmax = xmin * sx / 2.0, xmax * sx / 2.0
            ymin, ymax = ymin * sy / 2.0, ymax * sy / 2.0
            boxes.append([cls, xmin, ymin, xmax, ymax])
        difficult = list(s["difficult"])

        # Resize full image (PIL bilinear, per channel)
        img = np.stack([
            np.asarray(Image.fromarray(packed[c]).resize((iw, ih), Image.BILINEAR),
                       dtype=np.float32)
            for c in range(4)])

        # Horizontal flip (image + boxes)
        if self.augment and random.random() > 0.5:
            img = np.ascontiguousarray(img[:, :, ::-1])
            for b in boxes:
                b[1], b[3] = iw - b[3], iw - b[1]

        # Per-image per-channel max-normalize
        maxv = img.reshape(4, -1).max(axis=1, keepdims=True).reshape(4, 1, 1)
        maxv = np.clip(maxv, 1e-6, None)
        img = img / maxv

        if self.augment:
            # Gain scaling
            gain = random.uniform(*self.gain_range)
            img = img * gain
            # Black-level jitter (normalized units; 8-bit source dyn range 255)
            img = img + random.uniform(-self.bl_jitter / 255.0, self.bl_jitter / 255.0)
            img = np.clip(img, 0, None)

        # Drop degenerate boxes after scaling
        keep = [i for i, b in enumerate(boxes)
                if (b[3] - b[1]) >= 2.0 and (b[4] - b[2]) >= 2.0]
        boxes = [boxes[i] for i in keep]
        difficult = [difficult[i] for i in keep]

        img_t = torch.tensor(img, dtype=torch.float32)
        if boxes:
            boxes_t = torch.tensor(boxes, dtype=torch.float32)
            diff_t = torch.tensor(difficult, dtype=torch.float32)
        else:
            boxes_t = torch.zeros((0, 5), dtype=torch.float32)
            diff_t = torch.zeros((0,), dtype=torch.float32)

        return img_t, boxes_t, diff_t


def det_collate(batch):
    imgs = torch.stack([b[0] for b in batch])
    boxes = [b[1] for b in batch]
    diffs = [b[2] for b in batch]
    return imgs, boxes, diffs


def create_det_loaders(config):
    dcfg = config["data"]
    tcfg = config["training"]
    isz = tuple(dcfg.get("input_size", [128, 128]))
    aug = dcfg.get("augmentation", {})
    ds_args = dict(
        input_size=isz,
        gain_range=tuple(aug.get("gain_scaling", {}).get("range", [0.5, 2.0])),
        bl_jitter=aug.get("black_level_jitter", {}).get("max_jitter", 2),
    )
    loaders = {}
    for split in ["train", "val", "test"]:
        ds = LODRawDetDataset(
            os.path.join(dcfg["index_dir"], f"det_index_{split}.json"),
            augment=(split == "train"), **ds_args)
        loaders[split] = torch.utils.data.DataLoader(
            ds, batch_size=tcfg["batch_size"], shuffle=(split == "train"),
            num_workers=0, collate_fn=det_collate,
            drop_last=(split == "train"))
        print(f"{split}: {len(ds)} images")
    return loaders
