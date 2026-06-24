import os
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
import cv2


class MoNuSegParser:
    def __init__(self, root):
        self.root = root

        self.image_dir = os.path.join(root, "TissueImages")
        self.ann_dir = os.path.join(root, "Annotations")

        self.images = sorted([
            f for f in os.listdir(self.image_dir)
            if f.endswith(".tif")
        ])

    def __len__(self):
        return len(self.images)

    def load_image(self, idx):
        path = os.path.join(self.image_dir, self.images[idx])
        img = Image.open(path).convert("RGB")
        return np.array(img)

    def load_mask(self, idx):
        instance_mask = self.load_instance_mask(idx)
        return (instance_mask > 0).astype(np.uint8)

    def load_instance_mask(self, idx):
        img_name = self.images[idx]
        xml_name = img_name.replace(".tif", ".xml")
        xml_path = os.path.join(self.ann_dir, xml_name)

        tree = ET.parse(xml_path)
        root = tree.getroot()

        mask = np.zeros((1000, 1000), dtype=np.uint16)

        for instance_id, region in enumerate(root.iter("Region"), start=1):
            points = []

            for vertex in region.iter("Vertex"):
                x = int(float(vertex.attrib["X"]))
                y = int(float(vertex.attrib["Y"]))
                points.append([x, y])

            points = np.array(points, dtype=np.int32)
            cv2.fillPoly(mask, [points], instance_id)

        return mask
