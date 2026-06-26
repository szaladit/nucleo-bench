import os
import time

import numpy as np
from PIL import Image

from preprocessing.augmentation import apply_augmentation_variant, apply_spatial_variant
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


def _save_instance_mask(path, mask):
    mask = np.asarray(mask)
    if np.max(mask) > np.iinfo(np.uint16).max:
        raise ValueError(f"Instance mask has labels larger than uint16 can store: {path}")

    Image.fromarray(mask.astype(np.uint16)).save(path)


def _clear_png_files(*directories):
    for directory in directories:
        if not os.path.isdir(directory):
            continue

        for filename in os.listdir(directory):
            if filename.endswith(".png"):
                os.remove(os.path.join(directory, filename))


def _mask_has_annotation(path):
    mask = np.array(Image.open(path).convert("L"))
    return np.any(mask > 0)


def remove_empty_annotation_samples(output_dir):
    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")
    instance_mask_dir = os.path.join(output_dir, "instance_masks")

    if not os.path.isdir(image_dir) or not os.path.isdir(mask_dir):
        return 0

    removed_count = 0
    mask_filenames = sorted([
        filename
        for filename in os.listdir(mask_dir)
        if filename.endswith(".png")
    ])

    for filename in mask_filenames:
        mask_path = os.path.join(mask_dir, filename)
        image_path = os.path.join(image_dir, filename)

        if _mask_has_annotation(mask_path):
            continue

        os.remove(mask_path)
        if os.path.exists(image_path):
            os.remove(image_path)
        instance_mask_path = os.path.join(instance_mask_dir, filename)
        if os.path.exists(instance_mask_path):
            os.remove(instance_mask_path)
        removed_count += 1

    return removed_count


def count_preprocessed_samples(output_dir):
    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")

    if not os.path.isdir(image_dir) or not os.path.isdir(mask_dir):
        return 0

    image_names = {
        filename
        for filename in os.listdir(image_dir)
        if filename.endswith(".png")
    }
    mask_names = {
        filename
        for filename in os.listdir(mask_dir)
        if filename.endswith(".png")
    }

    return len(image_names & mask_names)


def _format_image_size(size):
    width, height = size
    return f"{height}x{width}"


def _read_png_size(directory, filename):
    path = os.path.join(directory, filename)
    with Image.open(path) as image:
        return image.size


def validate_preprocessed_sample_sizes(output_dir):
    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")
    instance_mask_dir = os.path.join(output_dir, "instance_masks")

    image_names = sorted([
        filename
        for filename in os.listdir(image_dir)
        if filename.endswith(".png")
    ])

    if not image_names:
        return

    reference_filename = image_names[0]
    reference_size = _read_png_size(image_dir, reference_filename)

    for filename in image_names:
        image_size = _read_png_size(image_dir, filename)
        if image_size != reference_size:
            raise ValueError(
                "Preprocessed samples have inconsistent image sizes in "
                f"{output_dir}. Expected {_format_image_size(reference_size)} "
                f"from {reference_filename}, but {filename} is "
                f"{_format_image_size(image_size)}. Enable CONFIG['use_tiling'] "
                "or regenerate preprocessing with uniform sample sizes."
            )

        mask_size = _read_png_size(mask_dir, filename)
        if mask_size != image_size:
            raise ValueError(
                "Preprocessed image and mask sizes do not match in "
                f"{output_dir}. {filename} image is {_format_image_size(image_size)}, "
                f"but its mask is {_format_image_size(mask_size)}."
            )

        instance_mask_path = os.path.join(instance_mask_dir, filename)
        if os.path.exists(instance_mask_path):
            instance_mask_size = _read_png_size(instance_mask_dir, filename)
            if instance_mask_size != image_size:
                raise ValueError(
                    "Preprocessed image and instance-mask sizes do not match in "
                    f"{output_dir}. {filename} image is {_format_image_size(image_size)}, "
                    f"but its instance mask is {_format_image_size(instance_mask_size)}."
                )


def preprocess_dataset(
    dataset,
    output_dir,
    variants=None,
    show_progress=True,
    progress_prefix="Preprocessing",
    resource_monitor=None,
):
    if variants is None:
        variants = ["original"]

    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")
    instance_mask_dir = os.path.join(output_dir, "instance_masks")
    os.makedirs(image_dir, exist_ok=True)
    os.makedirs(mask_dir, exist_ok=True)
    os.makedirs(instance_mask_dir, exist_ok=True)
    _clear_png_files(image_dir, mask_dir, instance_mask_dir)

    total_count = len(dataset) * len(variants)
    processed_count = 0
    start_time = time.perf_counter()

    if show_progress:
        print_progress(0, total_count, prefix=progress_prefix, suffix="elapsed time: 0.0s")

    for index in range(len(dataset)):
        image, mask = dataset[index]
        instance_mask = None
        if hasattr(dataset, "load_instance_mask"):
            instance_mask = dataset.load_instance_mask(index)

        for variant in variants:
            aug_image, aug_mask = apply_augmentation_variant(image, mask, variant)
            aug_image = np.ascontiguousarray(aug_image)
            aug_mask = np.ascontiguousarray(aug_mask)

            filename = f"sample_{index:06d}_{variant}.png"
            image_path = os.path.join(image_dir, filename)
            mask_path = os.path.join(mask_dir, filename)

            _save_image(image_path, aug_image)
            _save_mask(mask_path, aug_mask)
            if instance_mask is not None:
                instance_mask_path = os.path.join(instance_mask_dir, filename)
                aug_instance_mask = apply_spatial_variant(instance_mask, variant)
                _save_instance_mask(instance_mask_path, np.ascontiguousarray(aug_instance_mask))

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

    removed_count = remove_empty_annotation_samples(output_dir)
    if show_progress:
        print(f"Removed empty-annotation samples: {removed_count}")

    validate_preprocessed_sample_sizes(output_dir)

    return count_preprocessed_samples(output_dir)
