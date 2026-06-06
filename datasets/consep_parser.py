import os
import numpy as np
import scipy.io as sio
from PIL import Image


class CoNSePParser:
    def __init__(self, root_dir, split="Train"):
        self.root_dir = root_dir
        self.split = split

        self.image_dir = os.path.join(root_dir, "consep", split, "Images")
        self.label_dir = os.path.join(root_dir, "consep", split, "Labels")

        self.files = self._collect_files()

    def _collect_files(self):
        files = []

        for f in sorted(os.listdir(self.image_dir)):
            if not f.endswith(".png"):
                continue

            img_path = os.path.join(self.image_dir, f)
            label_path = os.path.join(
                self.label_dir,
                f.replace(".png", ".mat")
            )

            if os.path.exists(label_path):
                files.append((img_path, label_path))

        return files

    def __len__(self):
        return len(self.files)

    def load_image(self, idx):
        img_path, _ = self.files[idx]
        return np.array(Image.open(img_path))

    def load_mask(self, idx):
        _, mat_path = self.files[idx]

        mat = sio.loadmat(mat_path)

        # CoNSeP tipikusan egyik ezek közül
        # próbáljuk robusztusan kezelni

        possible_keys = ["inst_map", "instance_map", "label", "labels"]

        inst_map = None

        for k in possible_keys:
            if k in mat:
                inst_map = mat[k]
                break

        if inst_map is None:
            # fallback: első array
            for k in mat.keys():
                if not k.startswith("__"):
                    inst_map = mat[k]
                    break

        inst_map = np.array(inst_map)

        # biztos ami biztos
        inst_map = inst_map.astype(np.int32)

        return inst_map