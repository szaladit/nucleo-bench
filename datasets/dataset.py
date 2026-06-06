import numpy as np

from datasets.monuseg_parser import MoNuSegParser
from datasets.consep_parser import CoNSePParser


class Dataset:
    def __init__(self, name="monuseg", split="Train"):
        self.name = name.lower()
        self.split = split

        if self.name == "monuseg":
            self.backend = MoNuSegParser(
                annotations_dir="datasets/monuseg/Annotations",
                images_dir="datasets/monuseg/TissueImages"
            )

        elif self.name == "consep":
            self.backend = CoNSePParser(
                root_dir="datasets",
                split=split
            )

        else:
            raise ValueError("Unknown dataset")

    def __len__(self):
        return len(self.backend)

    def __getitem__(self, idx):
        image = self.backend.load_image(idx)
        mask = self.backend.load_mask(idx)

        image = self._normalize(image)

        return image, mask

    def _normalize(self, image):
        image = image.astype(np.float32)
        return image / 255.0