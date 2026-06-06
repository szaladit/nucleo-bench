import os
import numpy as np
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw


class MoNuSegParser:
    def __init__(self, annotations_dir, images_dir):
        self.annotations_dir = annotations_dir
        self.images_dir = images_dir

        self.files = self._collect_files()

    def _collect_files(self):
        files = []

        for f in os.listdir(self.images_dir):
            if f.endswith(".tif"):
                img_path = os.path.join(self.images_dir, f)
                xml_path = os.path.join(
                    self.annotations_dir,
                    f.replace(".tif", ".xml")
                )

                if os.path.exists(xml_path):
                    files.append((img_path, xml_path))

        return sorted(files)

    def __len__(self):
        return len(self.files)

    def load_image(self, idx):
        img_path, _ = self.files[idx]
        return np.array(Image.open(img_path))

    def load_mask(self, idx):
        img_path, xml_path = self.files[idx]

        image = Image.open(img_path)
        width, height = image.size

        mask = np.zeros((height, width), dtype=np.uint16)

        tree = ET.parse(xml_path)
        root = tree.getroot()

        instance_id = 1

        for region in root.iter("Region"):

            vertices = []

            for vertex in region.iter("Vertex"):
                x = float(vertex.attrib["X"])
                y = float(vertex.attrib["Y"])
                vertices.append((x, y))

            if len(vertices) > 2:
                img = Image.fromarray(mask)
                draw = ImageDraw.Draw(img)

                draw.polygon(vertices, outline=instance_id, fill=instance_id)

                mask = np.array(img)
                instance_id += 1

        return mask