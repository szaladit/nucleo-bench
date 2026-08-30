import os

import numpy as np
from PIL import Image


class AllDatasetsParser:
    def __init__(self, root, split="train"):
        self.root = root
        self.split = split.lower()
        self.split_dir = os.path.join(root, self.split)
        self.image_dir = os.path.join(self.split_dir, "images")
        self.mask_dir = os.path.join(self.split_dir, "masks")
        self.instance_mask_dir = os.path.join(self.split_dir, "instance_masks")

        if not os.path.isdir(self.image_dir) or not os.path.isdir(self.mask_dir):
            raise FileNotFoundError(f"AllDatasets split not found: {self.split_dir}")

        image_names = {
            filename
            for filename in os.listdir(self.image_dir)
            if filename.endswith(".png")
        }
        mask_names = {
            filename
            for filename in os.listdir(self.mask_dir)
            if filename.endswith(".png")
        }

        self.images = sorted(image_names & mask_names)
        if not self.images:
            raise FileNotFoundError(f"No AllDatasets image/mask pairs found in: {self.split_dir}")

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(path).convert("RGB"))

    def load_mask(self, idx):
        path = os.path.join(self.mask_dir, self.images[idx])
        mask = np.array(Image.open(path).convert("L"))
        return (mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        path = os.path.join(self.instance_mask_dir, self.images[idx])
        if not os.path.exists(path):
            return None

        return np.array(Image.open(path), dtype=np.uint16)
