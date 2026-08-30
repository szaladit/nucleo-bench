import os
import numpy as np
from PIL import Image
from scipy.io import loadmat


class ConSepParser:
    has_instance_masks = True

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
        instance_mask = self.load_instance_mask(idx)
        return (instance_mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        path = os.path.join(self.label_dir, self.images[idx].replace(".png", ".mat"))
        data = loadmat(path)
        return data["inst_map"].astype(np.uint16)

    def get_sample_id(self, idx):
        return f"consep:{self.split.lower()}:{os.path.splitext(self.images[idx])[0]}"

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_source_files(self):
        image_paths = [os.path.join(self.image_dir, name) for name in self.images]
        label_paths = [
            os.path.join(self.label_dir, name.replace(".png", ".mat"))
            for name in self.images
        ]
        return image_paths + label_paths
