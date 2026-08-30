import os

import numpy as np
from PIL import Image
from scipy.io import loadmat


class LizardParser:
    has_instance_masks = True

    def __init__(self, root):
        self.root = root
        self.label_dir = os.path.join(root, "lizard_labels", "Labels")
        self.image_dirs = [
            os.path.join(root, "lizard_images1"),
            os.path.join(root, "lizard_images2"),
        ]

        if not os.path.isdir(self.label_dir):
            raise FileNotFoundError(f"Lizard label directory not found: {self.label_dir}")

        image_paths = {}
        for image_dir in self.image_dirs:
            if not os.path.isdir(image_dir):
                continue

            for filename in os.listdir(image_dir):
                if filename.lower().endswith(".png"):
                    image_paths[os.path.splitext(filename)[0]] = os.path.join(image_dir, filename)

        label_paths = {
            os.path.splitext(filename)[0]: os.path.join(self.label_dir, filename)
            for filename in os.listdir(self.label_dir)
            if filename.lower().endswith(".mat")
        }

        self.samples = [
            (image_paths[stem], label_paths[stem])
            for stem in sorted(set(image_paths) & set(label_paths), key=lizard_sort_key)
        ]

        if not self.samples:
            raise FileNotFoundError(f"No Lizard image/label pairs found in: {root}")

    def __len__(self):
        return len(self.samples)

    def load_image(self, idx):
        image_path, _ = self.samples[idx]
        return np.array(Image.open(image_path).convert("RGB"))

    def load_mask(self, idx):
        instance_mask = self.load_instance_mask(idx)
        return (instance_mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        _, label_path = self.samples[idx]
        data = loadmat(label_path)
        return data["inst_map"].astype(np.uint16)

    def get_sample_id(self, idx):
        image_path, _ = self.samples[idx]
        return f"lizard:{os.path.splitext(os.path.basename(image_path))[0]}"

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_source_files(self):
        return [path for sample in self.samples for path in sample]


def lizard_sort_key(stem):
    prefix, _, suffix = stem.rpartition("_")
    if suffix.isdigit():
        return prefix, int(suffix)
    return stem, 0
