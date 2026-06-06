import os
import numpy as np
from PIL import Image


class ConSepParser:
    def __init__(self, root, split="Train"):
        self.root = root
        self.split = split

        self.image_dir = os.path.join(root, split, "Images")
        self.label_dir = os.path.join(root, split, "Labels")
        self.overlay_dir = os.path.join(root, split, "Overlay")

        self.images = sorted(os.listdir(self.image_dir))

    def load_image(self, idx):
        path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(path).convert("RGB"))

    def load_mask(self, idx):
        # ha .mat akkor később finomítjuk
        path = os.path.join(self.label_dir, self.images[idx].replace(".png", ".mat"))
        return np.load(path) if path.endswith(".npy") else None