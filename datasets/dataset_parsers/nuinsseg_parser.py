import os

import numpy as np
from PIL import Image


class NuInsSegParser:
    has_instance_masks = True

    def __init__(self, root):
        self.root = root

        if not os.path.isdir(root):
            raise FileNotFoundError(f"NuInsSeg dataset not found: {root}")

        self.samples = []
        for tissue_name in sorted(os.listdir(root)):
            tissue_dir = os.path.join(root, tissue_name)
            if not os.path.isdir(tissue_dir):
                continue

            image_dir = os.path.join(tissue_dir, "tissue images")
            label_dir = os.path.join(tissue_dir, "label masks")
            if not os.path.isdir(image_dir) or not os.path.isdir(label_dir):
                continue

            image_paths = {
                os.path.splitext(filename)[0]: os.path.join(image_dir, filename)
                for filename in os.listdir(image_dir)
                if filename.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
            }
            label_paths = {
                os.path.splitext(filename)[0]: os.path.join(label_dir, filename)
                for filename in os.listdir(label_dir)
                if filename.lower().endswith((".png", ".tif", ".tiff"))
            }

            for stem in sorted(set(image_paths) & set(label_paths), key=nuinsseg_sort_key):
                self.samples.append((image_paths[stem], label_paths[stem]))

        if not self.samples:
            raise FileNotFoundError(f"No NuInsSeg image/label pairs found in: {root}")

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
        return np.array(Image.open(label_path), dtype=np.uint16)

    def get_sample_id(self, idx):
        image_path, _ = self.samples[idx]
        return f"nuinsseg:{os.path.basename(os.path.dirname(os.path.dirname(image_path)))}:{os.path.splitext(os.path.basename(image_path))[0]}"

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_stratum(self, idx):
        image_path, _ = self.samples[idx]
        return os.path.basename(os.path.dirname(os.path.dirname(image_path)))

    def get_source_files(self):
        return [path for sample in self.samples for path in sample]


def nuinsseg_sort_key(stem):
    prefix, _, suffix = stem.rpartition("_")
    if suffix.isdigit():
        return prefix, int(suffix)
    return stem, 0
