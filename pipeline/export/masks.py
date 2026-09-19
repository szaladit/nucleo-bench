import numpy as np
from PIL import Image


def save_semantic_mask(mask, path):
    Image.fromarray(np.asarray(mask, dtype=np.uint8) * 255).save(path)


def save_instance_mask(mask, path):
    Image.fromarray(np.asarray(mask, dtype=np.uint16)).save(path)


def save_scalar_map(values, path):
    Image.fromarray(np.clip(np.asarray(values) * 255, 0, 255).astype(np.uint8)).save(path)
