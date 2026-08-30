import os

import numpy as np
from PIL import Image
from scipy.io import loadmat


class CPM17Parser:
    has_instance_masks = True

    def __init__(self, root, split="train"):
        self.root = root
        self.split = split.lower()

        self.image_dir = os.path.join(root, self.split, "Images")
        self.label_dir = os.path.join(root, self.split, "Labels")

        if not os.path.isdir(self.image_dir) or not os.path.isdir(self.label_dir):
            raise FileNotFoundError(f"CPM17 split not found: {os.path.join(root, self.split)}")

        image_names = {
            filename
            for filename in os.listdir(self.image_dir)
            if filename.endswith(".png")
        }
        label_names = {
            filename.replace(".mat", ".png")
            for filename in os.listdir(self.label_dir)
            if filename.endswith(".mat")
        }

        self.images = sorted(image_names & label_names)
        if not self.images:
            raise FileNotFoundError(f"No CPM17 image/label pairs found in: {root}")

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
        return f"cpm17:{self.split}:{os.path.splitext(self.images[idx])[0]}"

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_source_files(self):
        image_paths = [os.path.join(self.image_dir, name) for name in self.images]
        label_paths = [
            os.path.join(self.label_dir, name.replace(".png", ".mat"))
            for name in self.images
        ]
        return image_paths + label_paths
