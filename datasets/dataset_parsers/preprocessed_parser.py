import os

import numpy as np
from PIL import Image


class PreprocessedParser:
    def __init__(self, root):
        self.root = root
        self.image_dir = os.path.join(root, "images")
        self.mask_dir = os.path.join(root, "masks")
        self.instance_mask_dir = os.path.join(root, "instance_masks")
        self.type_mask_dir = os.path.join(root, "type_masks")

        if not os.path.isdir(self.image_dir) or not os.path.isdir(self.mask_dir):
            raise FileNotFoundError(f"Preprocessed dataset not found: {root}")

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

        if not image_names:
            raise FileNotFoundError(f"No preprocessed images found in: {self.image_dir}")

        missing_masks = sorted(image_names - mask_names)
        orphan_masks = sorted(mask_names - image_names)
        if missing_masks or orphan_masks:
            details = []
            if missing_masks:
                details.append(f"missing masks: {', '.join(missing_masks[:3])}")
            if orphan_masks:
                details.append(f"masks without images: {', '.join(orphan_masks[:3])}")
            raise FileNotFoundError(
                f"Preprocessed image/mask pairs are inconsistent in {root}: "
                + "; ".join(details)
            )

        self.images = sorted(image_names)
        self.has_instance_masks = os.path.isdir(self.instance_mask_dir)

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        image_path = os.path.join(self.image_dir, self.images[idx])
        return np.array(Image.open(image_path).convert("RGB"))

    def load_mask(self, idx):
        mask_path = os.path.join(self.mask_dir, self.images[idx])
        mask = np.array(Image.open(mask_path).convert("L"))
        return (mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        if not os.path.isdir(self.instance_mask_dir):
            return None

        mask_path = os.path.join(self.instance_mask_dir, self.images[idx])
        if not os.path.exists(mask_path):
            return None

        return np.array(Image.open(mask_path), dtype=np.uint16)

    def load_type_mask(self, idx):
        if not os.path.isdir(self.type_mask_dir):
            return None
        mask_path = os.path.join(self.type_mask_dir, self.images[idx])
        if not os.path.exists(mask_path):
            return None
        return np.array(Image.open(mask_path), dtype=np.uint8)

    def get_sample_id(self, idx):
        return os.path.splitext(self.images[idx])[0]

    def get_group_id(self, idx):
        return self.get_sample_id(idx)

    def get_source_files(self):
        paths = [
            os.path.join(self.image_dir, name)
            for name in self.images
        ] + [
            os.path.join(self.mask_dir, name)
            for name in self.images
        ]
        if self.has_instance_masks:
            paths.extend(
                os.path.join(self.instance_mask_dir, name)
                for name in self.images
                if os.path.exists(os.path.join(self.instance_mask_dir, name))
            )
        if os.path.isdir(self.type_mask_dir):
            paths.extend(
                os.path.join(self.type_mask_dir, name)
                for name in self.images
                if os.path.exists(os.path.join(self.type_mask_dir, name))
            )
        return paths
