import os

import numpy as np
from PIL import Image


class PanNukeParser:
    def __init__(self, root, split="train"):
        self.root = root
        self.split = split.lower()

        self.image_dir = os.path.join(root, self.split, "images")
        self.mask_dir = os.path.join(root, self.split, "masks")

        if not os.path.isdir(self.image_dir) or not os.path.isdir(self.mask_dir):
            raise FileNotFoundError(f"PanNuke split not found: {os.path.join(root, self.split)}")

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

        self.images = sorted(image_names & mask_names, key=pan_nuke_sort_key)
        if not self.images:
            raise FileNotFoundError(f"No PanNuke image/mask pairs found in: {root}")

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(path).convert("RGB"))

    def load_mask(self, idx):
        path = os.path.join(self.mask_dir, self.images[idx])
        mask = np.array(Image.open(path).convert("L"))
        return (mask > 0).astype(np.uint8)


def pan_nuke_sort_key(filename):
    stem = os.path.splitext(filename)[0]
    parts = stem.split("-")

    if len(parts) == 2 and all(part.isdigit() for part in parts):
        return 0, int(parts[0]), int(parts[1])

    return 1, stem
