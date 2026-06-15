import os
import time

import numpy as np
from PIL import Image

from preprocessing.augmentation import apply_augmentation_variant
from utils.progress import format_elapsed, print_progress


def _save_image(path, image):
    image = np.asarray(image)

    if image.dtype != np.uint8:
        image = np.clip(image, 0, 255).astype(np.uint8)

    Image.fromarray(image).save(path)


def _save_mask(path, mask):
    mask = np.asarray(mask)
    mask = (mask > 0).astype(np.uint8) * 255
    Image.fromarray(mask).save(path)


def save_preprocessed_dataset(
    dataset,
    output_dir,
    variants=None,
    overwrite=True,
    show_progress=True,
    progress_prefix="Preprocessing",
    resource_monitor=None,
):
    if variants is None:
        variants = ["original"]

    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")
    os.makedirs(image_dir, exist_ok=True)
    os.makedirs(mask_dir, exist_ok=True)

    saved_count = 0
    total_count = len(dataset) * len(variants)
    processed_count = 0
    start_time = time.perf_counter()

    if show_progress:
        print_progress(0, total_count, prefix=progress_prefix, suffix="elapsed time: 0.0s")

    for index in range(len(dataset)):
        image, mask = dataset[index]

        for variant in variants:
            aug_image, aug_mask = apply_augmentation_variant(image, mask, variant)
            aug_image = np.ascontiguousarray(aug_image)
            aug_mask = np.ascontiguousarray(aug_mask)

            filename = f"sample_{index:06d}_{variant}.png"
            image_path = os.path.join(image_dir, filename)
            mask_path = os.path.join(mask_dir, filename)

            if not overwrite and os.path.exists(image_path) and os.path.exists(mask_path):
                processed_count += 1
                if resource_monitor is not None:
                    resource_monitor.sample(processed_count)
                if show_progress:
                    print_progress(
                        processed_count,
                        total_count,
                        prefix=progress_prefix,
                        suffix=f"elapsed time: {format_elapsed(time.perf_counter() - start_time)}",
                    )
                continue

            _save_image(image_path, aug_image)
            _save_mask(mask_path, aug_mask)
            saved_count += 1
            processed_count += 1
            if resource_monitor is not None:
                resource_monitor.sample(processed_count)

            if show_progress:
                print_progress(
                    processed_count,
                    total_count,
                    prefix=progress_prefix,
                    suffix=f"elapsed time: {format_elapsed(time.perf_counter() - start_time)}",
                )

    return saved_count
