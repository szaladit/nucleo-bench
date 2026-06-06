import os
import numpy as np
from PIL import Image
from scipy.io import loadmat


class ConSepParser:
    def __init__(self, root, split="Train"):
        self.root = root
        self.split = split

        self.image_dir = os.path.join(root, split, "Images")
        self.label_dir = os.path.join(root, split, "Labels")
        self.overlay_dir = os.path.join(root, split, "Overlay")

        self.images = sorted([
            f for f in os.listdir(self.image_dir)
            if f.endswith(".png")
        ])

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(path).convert("RGB"))

    def load_mask(self, idx):
        path = os.path.join(self.label_dir, self.images[idx].replace(".png", ".mat"))
        data = loadmat(path)
        mask = data["inst_map"] > 0
        return mask.astype(np.uint8)
