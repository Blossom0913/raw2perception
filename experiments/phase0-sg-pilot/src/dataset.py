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

    def _discover_classes(self) -> List[str]:
        """Discover class directories. Falls back to CLASS_NAMES if dirs match,
        else auto-discovers any subdirectory containing *_raw.npy (sorted)."""
        class_dirs = []
        for name in sorted(os.listdir(self.root)):
            d = os.path.join(self.root, name)
            if os.path.isdir(d) and glob.glob(os.path.join(d, "*_raw.npy")):
                class_dirs.append(name)
        if class_dirs:
            return class_dirs
        return [c for c in self.CLASS_NAMES
                if os.path.isdir(os.path.join(self.root, c))]

    def _build_sample_list(self):
        """Scan directory and build (path, label) list."""
        class_names = self._discover_classes()
        for cls_idx, cls_name in enumerate(class_names):
            cls_dir = os.path.join(self.root, cls_name)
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
        self.class_names = class_names

    def __len__(self) -> int:
        return len(self.samples)

    def _load_raw(self, path: str) -> np.ndarray:
        """Load RAW image and pack to 4-channel RGGB."""
        raw = np.load(path)  # [H, W] or [H, W, 1] mosaiced
        if raw.ndim == 3:
            raw = raw.squeeze(-1)

        H, W = raw.shape
        # Crop to even dimensions (Bayer packing requires H, W divisible by 2)
        H_even, W_even = H - (H % 2), W - (W % 2)
        raw = raw[:H_even, :W_even]
        H, W = raw.shape
        # Pack RGGB: 4 sub-images, each [H/2, W/2]
        packed = np.zeros((4, H // 2, W // 2), dtype=np.float32)
        packed[0] = raw[0::2, 0::2]  # R
        packed[1] = raw[0::2, 1::2]  # G1
        packed[2] = raw[1::2, 0::2]  # G2
        packed[3] = raw[1::2, 1::2]  # B

        return packed

    def _resize_to_crop(self, raw: np.ndarray, random_crop: bool) -> np.ndarray:
        """Crop/pad each dimension independently to exactly crop_size."""
        C, H, W = raw.shape
        ch, cw = self.crop_size
        # Crop dims that are too large
        if H > ch:
            top = random.randint(0, H - ch) if random_crop else (H - ch) // 2
            raw = raw[:, top:top + ch, :]
            H = ch
        if W > cw:
            left = random.randint(0, W - cw) if random_crop else (W - cw) // 2
            raw = raw[:, :, left:left + cw]
            W = cw
        # Pad dims that are too small
        if H < ch or W < cw:
            pad_h = ch - H
            pad_w = cw - W
            raw = np.pad(raw, ((0, 0), (pad_h // 2, pad_h - pad_h // 2),
                               (pad_w // 2, pad_w - pad_w // 2)),
                         mode='reflect')
        return raw

    def _apply_augmentation(self, raw: np.ndarray, meta: dict) -> np.ndarray:
        """Apply online augmentation to packed RAW.

        Note: raw is already normalized to [0,1] per-image. Black level jitter
        of N LSB (12-bit sensor scale) is converted to normalized units via the
        sensor dynamic range from metadata.
        """
        # Gain scaling
        if self.gain_range:
            gain = random.uniform(self.gain_range[0], self.gain_range[1])
            raw = raw * gain

        # Black level jitter (±N LSB, converted to normalized units)
        if self.bl_jitter > 0:
            wl = meta.get("white_level", 4095.0)
            blv = meta.get("black_level", 200.0)
            dyn_range = max(1.0, float(wl) - float(blv))
            jitter_norm = self.bl_jitter / dyn_range
            bl = random.uniform(-jitter_norm, jitter_norm)
            raw = raw + bl

        # Clip to valid range
        raw = np.clip(raw, 0, None)

        # Random crop / pad to fixed size
        raw = self._resize_to_crop(raw, random_crop=True)

        # Horizontal flip
        if self.use_hflip and random.random() > 0.5:
            raw = np.ascontiguousarray(raw[:, :, ::-1])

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
            # Center crop / pad for eval
            raw = self._resize_to_crop(raw, random_crop=False)

        # Convert to tensor (always copy to avoid shared-storage collate issues)
        raw_tensor = torch.tensor(raw, dtype=torch.float32)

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

    # num_workers=0: macOS MPS long runs crashed with "Shared memory manager
    # connection has timed out" at num_workers=4 (R006, epoch 7)
    train_loader = DataLoader(
        train_ds, batch_size=batch_size, shuffle=True,
        num_workers=0, drop_last=True,
    )
    val_loader = DataLoader(
        val_ds, batch_size=batch_size, shuffle=False,
        num_workers=0,
    )
    test_loader = DataLoader(
        test_ds, batch_size=batch_size, shuffle=False,
        num_workers=0,
    )

    print(f"Dataset sizes: train={len(train_ds)}, val={len(val_ds)}, test={len(test_ds)}")

    return {
        "train": train_loader,
        "val": val_loader,
        "test": test_loader,
    }
