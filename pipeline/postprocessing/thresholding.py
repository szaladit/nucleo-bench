import numpy as np


def probability_to_binary_mask(probability_map, threshold):
    probability_map = np.asarray(probability_map)
    return (probability_map > threshold).astype(np.uint8)
