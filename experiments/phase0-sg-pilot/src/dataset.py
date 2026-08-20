"""
Dataset loader for LOD (Low-light Object Detection) Phase 0 pilot.

Phase 0 uses LOD for 8-class classification (not detection).
80/10/10 train/val/test split.

RAW Bayer packing: RGGB 4-channel packing from mosaiced RAW.
"""

import os
import glob
import json
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from typing import Tuple, List, Optional, Dict
import yaml
import random


class LODRawDataset(Dataset):
    """LOD RAW dataset for classification.

    Expects data prepared by data/prepare.py with structure:
        data/LOD/
        ├── train/
        │   ├── class_0/
        │   │   ├── img001_raw.npy
        │   │   ├── img001_meta.json  (black_level, gain, etc.)
        │   │   └── ...
        │   ├── class_1/
        │   └── ...
        ├── val/
        └── test/
    """

    CLASS_NAMES = [
        "bicycle", "bus", "car", "motorbike", "person",
        "train", "truck", "trailer"
    ]

    def __init__(self, root: str, split: str = "train",
                 crop_size: Tuple[int, int] = (256, 256),
                 augment: bool = True, config: dict = None):
        self.root = os.path.join(root, split)
        self.split = split
        self.crop_size = crop_size
        self.augment = augment and (split == "train")

        # Load augmentation config
        if config and "augmentation" in config:
            aug_cfg = config["augmentation"]
            self.gain_range = aug_cfg.get("gain_scaling", {}).get("range", [0.5, 2.0])
            self.bl_jitter = aug_cfg.get("black_level_jitter", {}).get("max_jitter", 2)
            self.use_hflip = aug_cfg.get("horizontal_flip", {}).get("enabled", True)
        else:
            self.gain_range = [0.5, 2.0]
            self.bl_jitter = 2
            self.use_hflip = True

        # Build sample list
        self.samples: List[Dict] = []
        self._build_sample_list()

    def _build_sample_list(self):
        """Scan directory and build (path, label) list."""
        for cls_idx, cls_name in enumerate(self.CLASS_NAMES):
            cls_dir = os.path.join(self.root, cls_name)
            if not os.path.isdir(cls_dir):
                continue
            for npy_path in sorted(glob.glob(os.path.join(cls_dir, "*_raw.npy"))):
                meta_path = npy_path.replace("_raw.npy", "_meta.json")
                meta = {}
                if os.path.exists(meta_path):
                    with open(meta_path) as f:
                        meta = json.load(f)
                self.samples.append({
                    "raw_path": npy_path,
                    "meta": meta,
                    "label": cls_idx,
                })

    def __len__(self) -> int:
        return len(self.samples)

    def _load_raw(self, path: str) -> np.ndarray:
        """Load RAW image and pack to 4-channel RGGB."""
        raw = np.load(path)  # [H, W] or [H, W, 1] mosaiced
        if raw.ndim == 3:
            raw = raw.squeeze(-1)

        H, W = raw.shape
        # Pack RGGB: 4 sub-images, each [H/2, W/2]
        packed = np.zeros((4, H // 2, W // 2), dtype=np.float32)
        packed[0] = raw[0::2, 0::2]  # R
        packed[1] = raw[0::2, 1::2]  # G1
        packed[2] = raw[1::2, 0::2]  # G2
        packed[3] = raw[1::2, 1::2]  # B

        return packed

    def _apply_augmentation(self, raw: np.ndarray, meta: dict) -> np.ndarray:
        """Apply online augmentation to packed RAW."""
        # Gain scaling
        if self.gain_range:
            gain = random.uniform(self.gain_range[0], self.gain_range[1])
            raw = raw * gain

        # Black level jitter
        if self.bl_jitter > 0:
            bl = random.uniform(-self.bl_jitter, self.bl_jitter)
            raw = raw + bl

        # Clip to valid range
        raw = np.clip(raw, 0, None)

        # Random crop
        C, H, W = raw.shape
        ch, cw = self.crop_size
        if H > ch or W > cw:
            top = random.randint(0, max(0, H - ch))
            left = random.randint(0, max(0, W - cw))
            raw = raw[:, top:top + ch, left:left + cw]
        elif H < ch or W < cw:
            # Pad if smaller
            pad_h = max(0, ch - H)
            pad_w = max(0, ch - W)
            raw = np.pad(raw, ((0, 0), (pad_h // 2, pad_h - pad_h // 2),
                               (pad_w // 2, pad_w - pad_w // 2)),
                         mode='reflect')

        # Horizontal flip
        if self.use_hflip and random.random() > 0.5:
            raw = raw[:, :, ::-1].copy()

        return raw

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        sample = self.samples[idx]
        raw = self._load_raw(sample["raw_path"])

        # Normalize using metadata
        meta = sample["meta"]
        black_level = meta.get("black_level", 0.0)
        raw = raw - black_level
        raw = raw.astype(np.float32)

        # Normalize per image
        max_val = raw.max()
        if max_val > 0:
            raw = raw / max_val

        if self.augment:
            raw = self._apply_augmentation(raw, meta)
        else:
            # Center crop or pad for eval
            C, H, W = raw.shape
            ch, cw = self.crop_size
            if H > ch:
                top = (H - ch) // 2
                raw = raw[:, top:top + ch, :]
            if W > cw:
                left = (W - cw) // 2
                raw = raw[:, :, left:left + cw]
            if H < ch or W < cw:
                pad_h = max(0, ch - H)
                pad_w = max(0, cw - W)
                raw = np.pad(raw, ((0, 0), (pad_h // 2, pad_h - pad_h // 2),
                                   (pad_w // 2, pad_w - pad_w // 2)),
                             mode='reflect')

        # Convert to tensor
        raw_tensor = torch.from_numpy(raw).float()

        return raw_tensor, sample["label"]


def create_data_loaders(config: dict) -> Dict[str, DataLoader]:
    """Create train/val/test data loaders from config."""
    data_cfg = config["data"]
    data_dir = data_cfg["data_dir"]
    crop_size = tuple(data_cfg.get("input_size", [256, 256]))
    batch_size = config["training"]["batch_size"]

    train_ds = LODRawDataset(
        root=data_dir, split="train",
        crop_size=crop_size, augment=True, config=config,
    )
    val_ds = LODRawDataset(
        root=data_dir, split="val",
        crop_size=crop_size, augment=False, config=config,
    )
    test_ds = LODRawDataset(
        root=data_dir, split="test",
        crop_size=crop_size, augment=False, config=config,
    )

    train_loader = DataLoader(
        train_ds, batch_size=batch_size, shuffle=True,
        num_workers=4, pin_memory=True, drop_last=True,
    )
    val_loader = DataLoader(
        val_ds, batch_size=batch_size, shuffle=False,
        num_workers=4, pin_memory=True,
    )
    test_loader = DataLoader(
        test_ds, batch_size=batch_size, shuffle=False,
        num_workers=4, pin_memory=True,
    )

    print(f"Dataset sizes: train={len(train_ds)}, val={len(val_ds)}, test={len(test_ds)}")

    return {
        "train": train_loader,
        "val": val_loader,
        "test": test_loader,
    }
