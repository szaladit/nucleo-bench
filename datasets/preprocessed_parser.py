import os

import numpy as np
from PIL import Image


class PreprocessedParser:
    def __init__(self, root):
        self.root = root
        self.image_dir = os.path.join(root, "images")
        self.mask_dir = os.path.join(root, "masks")

        if not os.path.isdir(self.image_dir) or not os.path.isdir(self.mask_dir):
            raise FileNotFoundError(f"Preprocessed dataset not found: {root}")

        self.images = sorted([
            filename
            for filename in os.listdir(self.image_dir)
            if filename.endswith(".png")
        ])

        if not self.images:
            raise FileNotFoundError(f"No preprocessed images found in: {self.image_dir}")

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        image_path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(image_path).convert("RGB"))

    def load_mask(self, idx):
        mask_path = os.path.join(self.mask_dir, self.images[idx])
        mask = np.array(Image.open(mask_path).convert("L"))
        return (mask > 0).astype(np.uint8)
