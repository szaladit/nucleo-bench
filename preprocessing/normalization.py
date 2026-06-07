import numpy as np


def normalize(image):
    image = image.astype(np.float32) / 255.0
    return image
