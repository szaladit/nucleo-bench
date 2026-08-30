import os
import xml.etree.ElementTree as ET

import cv2
import numpy as np
from PIL import Image


class MoNuSACParser:
    has_instance_masks = True

    def __init__(self, root):
        self.root = root

        if not os.path.isdir(root):
            raise FileNotFoundError(f"MoNuSAC dataset not found: {root}")

        self.samples = []
        for current_root, _, filenames in os.walk(root):
            image_names = {
                filename
                for filename in filenames
                if filename.lower().endswith((".tif", ".tiff"))
            }
            xml_names = {
                os.path.splitext(filename)[0]
                for filename in filenames
                if filename.lower().endswith(".xml")
            }

            for image_name in image_names:
                stem = os.path.splitext(image_name)[0]
                if stem in xml_names:
                    self.samples.append((
                        os.path.join(current_root, image_name),
                        os.path.join(current_root, f"{stem}.xml"),
                    ))

        self.samples = sorted(
            self.samples,
            key=lambda sample: os.path.relpath(sample[0], root).lower(),
        )

        if not self.samples:
            raise FileNotFoundError(f"No MoNuSAC image/XML pairs found in: {root}")

    def __len__(self):
        return len(self.samples)

    def load_image(self, idx):
        image_path, _ = self.samples[idx]
        return np.array(Image.open(image_path).convert("RGB"))

    def load_mask(self, idx):
        instance_mask = self.load_instance_mask(idx)
        return (instance_mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        image_path, xml_path = self.samples[idx]

        with Image.open(image_path) as image:
            width, height = image.size

        mask = np.zeros((height, width), dtype=np.uint16)
        tree = ET.parse(xml_path)
        root = tree.getroot()

        for instance_id, region in enumerate(root.iter("Region"), start=1):
            points = []

            for vertex in region.iter("Vertex"):
                x = int(float(vertex.attrib["X"]))
                y = int(float(vertex.attrib["Y"]))
                x = min(max(x, 0), width - 1)
                y = min(max(y, 0), height - 1)
                points.append([x, y])

            if len(points) < 3:
                continue

            points = np.array(points, dtype=np.int32)
            cv2.fillPoly(mask, [points], instance_id)

        return mask

    def get_sample_id(self, idx):
        image_path, _ = self.samples[idx]
        return f"monusac:{os.path.splitext(os.path.basename(image_path))[0]}"

    def get_group_id(self, idx):
        image_path, _ = self.samples[idx]
        return f"monusac:{os.path.basename(os.path.dirname(image_path))}"

    def get_source_files(self):
        return [path for sample in self.samples for path in sample]
