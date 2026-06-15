import numpy as np


def apply_augmentation_variant(image, mask, variant):
    if variant == "original":
        return image, mask
    if variant == "hflip":
        return np.flip(image, axis=1), np.flip(mask, axis=1)
    if variant == "vflip":
        return np.flip(image, axis=0), np.flip(mask, axis=0)
    if variant == "rot90":
        return np.rot90(image, k=1, axes=(0, 1)), np.rot90(mask, k=1, axes=(0, 1))
    if variant == "rot180":
        return np.rot90(image, k=2, axes=(0, 1)), np.rot90(mask, k=2, axes=(0, 1))
    if variant == "rot270":
        return np.rot90(image, k=3, axes=(0, 1)), np.rot90(mask, k=3, axes=(0, 1))

    raise ValueError(f"Unknown augmentation variant: {variant}")


def augment(
    image,
    mask,
    flip_probability=0.5,
    rotation_angles=(0, 90, 180, 270),
):
    if np.random.rand() < flip_probability:
        image = np.flip(image, axis=1)
        mask = np.flip(mask, axis=1)

    if np.random.rand() < flip_probability:
        image = np.flip(image, axis=0)
        mask = np.flip(mask, axis=0)

    angle = np.random.choice(rotation_angles)
    k = angle // 90

    if k:
        image = np.rot90(image, k=k, axes=(0, 1))
        mask = np.rot90(mask, k=k, axes=(0, 1))

    return np.ascontiguousarray(image), np.ascontiguousarray(mask)
