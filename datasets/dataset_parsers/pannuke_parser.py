import os

import numpy as np


class PanNukeParser:
    SPLIT_LAYOUT = {
        "train": ("Training", "fold1"),
        "training": ("Training", "fold1"),
        "eval": ("Validation", "fold2"),
        "test": ("Testing", "fold3"),
        "testing": ("Testing", "fold3"),
    }
    has_instance_masks = True

    def __init__(self, root, split="train"):
        self.root = root
        self.split = split.lower()

        if self.split not in self.SPLIT_LAYOUT:
            available = ", ".join(sorted(self.SPLIT_LAYOUT))
            raise ValueError(f"Unknown PanNuke split '{split}'. Available: {available}")

        directory, fold = self.SPLIT_LAYOUT[self.split]
        self.fold = fold
        self.image_path = os.path.join(root, directory, "images", fold, "images.npy")
        self.type_path = os.path.join(root, directory, "images", fold, "types.npy")
        self.mask_path = os.path.join(root, directory, "masks", fold, "masks.npy")

        for path in self.get_source_files():
            if not os.path.isfile(path):
                raise FileNotFoundError(f"PanNuke source file not found: {path}")

        self.images = np.load(self.image_path, mmap_mode="r")
        self.masks = np.load(self.mask_path, mmap_mode="r")
        self.types = np.load(self.type_path, mmap_mode="r")
        if len(self.images) != len(self.masks) or len(self.images) != len(self.types):
            raise ValueError(
                f"PanNuke {fold} arrays have inconsistent lengths: "
                f"images={len(self.images)}, masks={len(self.masks)}, types={len(self.types)}"
            )
        if self.images.shape[1:] != (256, 256, 3):
            raise ValueError(f"Unexpected PanNuke image shape: {self.images.shape}")
        if self.masks.shape[1:] != (256, 256, 6):
            raise ValueError(f"Unexpected PanNuke mask shape: {self.masks.shape}")

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        return np.asarray(self.images[idx]).astype(np.uint8)

    def load_mask(self, idx):
        return np.any(self.masks[idx, ..., :5] > 0, axis=-1).astype(np.uint8)

    def _build_instance_and_type_masks(self, idx):
        class_masks = np.asarray(self.masks[idx, ..., :5])
        instance_mask = np.zeros(class_masks.shape[:2], dtype=np.uint16)
        type_mask = np.zeros(class_masks.shape[:2], dtype=np.uint8)
        next_instance_id = 1

        for class_index in range(class_masks.shape[-1]):
            class_mask = class_masks[..., class_index].astype(np.uint16)
            for source_instance_id in np.unique(class_mask):
                if source_instance_id == 0:
                    continue
                pixels = (class_mask == source_instance_id) & (instance_mask == 0)
                if not np.any(pixels):
                    continue
                instance_mask[pixels] = next_instance_id
                type_mask[pixels] = class_index + 1
                next_instance_id += 1

        return instance_mask, type_mask

    def load_instance_mask(self, idx):
        return self._build_instance_and_type_masks(idx)[0]

    def load_type_mask(self, idx):
        return self._build_instance_and_type_masks(idx)[1]

    def get_sample_id(self, idx):
        return f"pannuke:{self.fold}:{idx:06d}"

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_stratum(self, idx):
        return str(self.types[idx])

    def get_source_files(self):
        return [self.image_path, self.mask_path, self.type_path]
