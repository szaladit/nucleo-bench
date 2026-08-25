import numpy as np


def apply_spatial_variant(array, variant):
    if variant == "original":
        return array
    if variant == "hflip":
        return np.flip(array, axis=1)
    if variant == "vflip":
        return np.flip(array, axis=0)
    if variant == "rot90":
        return np.rot90(array, k=1, axes=(0, 1))
    if variant == "rot180":
        return np.rot90(array, k=2, axes=(0, 1))
    if variant == "rot270":
        return np.rot90(array, k=3, axes=(0, 1))

    raise ValueError(f"Unknown augmentation variant: {variant}")


def apply_augmentation_variant(image, mask, variant):
    return apply_spatial_variant(image, variant), apply_spatial_variant(mask, variant)
