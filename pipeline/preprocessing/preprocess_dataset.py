import os
import time

import numpy as np
from PIL import Image

from pipeline.preprocessing.augmentation import apply_augmentation_variant, apply_spatial_variant
from config.sys_config import STRICT_PREPROCESSED_SIZE_VALIDATION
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


def _save_type_mask(path, mask):
    mask = np.asarray(mask)
    if np.max(mask) > np.iinfo(np.uint8).max:
        raise ValueError(f"Type mask has labels larger than uint8 can store: {path}")
    Image.fromarray(mask.astype(np.uint8)).save(path)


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
    type_mask_dir = os.path.join(output_dir, "type_masks")

    if not os.path.isdir(image_dir) or not os.path.isdir(mask_dir):
        return 0

    removed_count = 0
    mask_filenames = sorted([
        filename
        for filename in os.listdir(mask_dir)
        if filename.endswith(".png")
    ])
    total_count = len(mask_filenames)
    start_time = time.perf_counter()
    print_progress(
        0,
        total_count,
        prefix="Removing empty-annotation samples",
        suffix="Elapsed Time: 0.0s",
    )

    for index, filename in enumerate(mask_filenames, start=1):
        mask_path = os.path.join(mask_dir, filename)
        image_path = os.path.join(image_dir, filename)

        if _mask_has_annotation(mask_path):
            print_progress(
                index,
                total_count,
                prefix="Removing empty-annotation samples",
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )
            continue

        os.remove(mask_path)
        if os.path.exists(image_path):
            os.remove(image_path)
        instance_mask_path = os.path.join(instance_mask_dir, filename)
        if os.path.exists(instance_mask_path):
            os.remove(instance_mask_path)
        type_mask_path = os.path.join(type_mask_dir, filename)
        if os.path.exists(type_mask_path):
            os.remove(type_mask_path)
        removed_count += 1
        print_progress(
            index,
            total_count,
            prefix="Removing empty-annotation samples",
            suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
        )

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


def dataset_has_instance_masks(dataset):
    if hasattr(dataset, "has_instance_masks"):
        return bool(dataset.has_instance_masks)

    if len(dataset) == 0 or not hasattr(dataset, "load_instance_mask"):
        return False

    sample_count = min(len(dataset), 16)
    for index in range(sample_count):
        if dataset.load_instance_mask(index) is not None:
            return True

    return False


def dataset_has_type_masks(dataset):
    if len(dataset) == 0 or not hasattr(dataset, "load_type_mask"):
        return False
    sample_count = min(len(dataset), 16)
    return any(dataset.load_type_mask(index) is not None for index in range(sample_count))


def validate_preprocessed_file_sets(
    output_dir,
    expect_instance_masks=False,
    expect_type_masks=False,
):
    image_dir = os.path.join(output_dir, "images")
    mask_dir = os.path.join(output_dir, "masks")
    instance_mask_dir = os.path.join(output_dir, "instance_masks")
    type_mask_dir = os.path.join(output_dir, "type_masks")

    if not os.path.isdir(image_dir) or not os.path.isdir(mask_dir):
        raise FileNotFoundError(f"Preprocessed image/mask directories are missing in: {output_dir}")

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

    if not image_names:
        raise FileNotFoundError(f"No preprocessed images found in: {image_dir}")

    missing_masks = sorted(image_names - mask_names)
    orphan_masks = sorted(mask_names - image_names)
    if missing_masks or orphan_masks:
        details = []
        if missing_masks:
            details.append(f"missing masks: {', '.join(missing_masks[:3])}")
        if orphan_masks:
            details.append(f"masks without images: {', '.join(orphan_masks[:3])}")
        raise FileNotFoundError(
            f"Preprocessed image/mask pairs are inconsistent in {output_dir}: "
            + "; ".join(details)
        )

    if expect_instance_masks:
        if not os.path.isdir(instance_mask_dir):
            raise FileNotFoundError(f"Preprocessed instance-mask directory is missing in: {output_dir}")

        instance_mask_names = {
            filename
            for filename in os.listdir(instance_mask_dir)
            if filename.endswith(".png")
        }
        missing_instance_masks = sorted(image_names - instance_mask_names)
        orphan_instance_masks = sorted(instance_mask_names - image_names)
        if missing_instance_masks or orphan_instance_masks:
            details = []
            if missing_instance_masks:
                details.append(f"missing instance masks: {', '.join(missing_instance_masks[:3])}")
            if orphan_instance_masks:
                details.append(f"instance masks without images: {', '.join(orphan_instance_masks[:3])}")
            raise FileNotFoundError(
                f"Preprocessed image/instance-mask pairs are inconsistent in {output_dir}: "
                + "; ".join(details)
            )

    if expect_type_masks:
        if not os.path.isdir(type_mask_dir):
            raise FileNotFoundError(f"Preprocessed type-mask directory is missing in: {output_dir}")
        type_mask_names = {
            filename
            for filename in os.listdir(type_mask_dir)
            if filename.endswith(".png")
        }
        missing_type_masks = sorted(image_names - type_mask_names)
        orphan_type_masks = sorted(type_mask_names - image_names)
        if missing_type_masks or orphan_type_masks:
            raise FileNotFoundError(
                f"Preprocessed image/type-mask pairs are inconsistent in {output_dir}."
            )

    return len(image_names)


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
    type_mask_dir = os.path.join(output_dir, "type_masks")

    image_names = sorted([
        filename
        for filename in os.listdir(image_dir)
        if filename.endswith(".png")
    ])

    if not image_names:
        return

    total_count = len(image_names)
    start_time = time.perf_counter()
    print_progress(
        0,
        total_count,
        prefix="Validating preprocessed samples",
        suffix="Elapsed Time: 0.0s",
    )

    reference_filename = image_names[0]
    reference_size = _read_png_size(image_dir, reference_filename)

    for index, filename in enumerate(image_names, start=1):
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

        type_mask_path = os.path.join(type_mask_dir, filename)
        if os.path.exists(type_mask_path):
            type_mask_size = _read_png_size(type_mask_dir, filename)
            if type_mask_size != image_size:
                raise ValueError(
                    "Preprocessed image and type-mask sizes do not match in "
                    f"{output_dir}. {filename} image is {_format_image_size(image_size)}, "
                    f"but its type mask is {_format_image_size(type_mask_size)}."
                )

        print_progress(
            index,
            total_count,
            prefix="Validating preprocessed samples",
            suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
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
    type_mask_dir = os.path.join(output_dir, "type_masks")
    has_instance_masks = dataset_has_instance_masks(dataset)
    has_type_masks = dataset_has_type_masks(dataset)

    os.makedirs(image_dir, exist_ok=True)
    os.makedirs(mask_dir, exist_ok=True)
    if has_instance_masks:
        os.makedirs(instance_mask_dir, exist_ok=True)
    if has_type_masks:
        os.makedirs(type_mask_dir, exist_ok=True)
    _clear_png_files(image_dir, mask_dir, instance_mask_dir, type_mask_dir)

    total_count = len(dataset) * len(variants)
    processed_count = 0
    start_time = time.perf_counter()

    if show_progress:
        print_progress(0, total_count, prefix=progress_prefix, suffix="Elapsed Time: 0.0s")

    for index in range(len(dataset)):
        image, mask = dataset[index]
        instance_mask = None
        type_mask = None
        if has_instance_masks:
            instance_mask = dataset.load_instance_mask(index)
            if instance_mask is None:
                raise ValueError(
                    f"Dataset declares instance masks, but sample {index} has no instance annotation."
                )
        if has_type_masks:
            type_mask = dataset.load_type_mask(index)
            if type_mask is None:
                raise ValueError(
                    f"Dataset declares type masks, but sample {index} has no type annotation."
                )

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
            if type_mask is not None:
                type_mask_path = os.path.join(type_mask_dir, filename)
                aug_type_mask = apply_spatial_variant(type_mask, variant)
                _save_type_mask(type_mask_path, np.ascontiguousarray(aug_type_mask))

            processed_count += 1
            if resource_monitor is not None:
                resource_monitor.sample(processed_count)

            if show_progress:
                print_progress(
                    processed_count,
                    total_count,
                    prefix=progress_prefix,
                    suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
                )

    removed_count = remove_empty_annotation_samples(output_dir)
    if show_progress:
        print(f"Removed empty-annotation samples: {removed_count}")

    sample_count = validate_preprocessed_file_sets(
        output_dir,
        expect_instance_masks=has_instance_masks,
        expect_type_masks=has_type_masks,
    )
    print(f"Validated preprocessed file pairs: {sample_count}")
    if STRICT_PREPROCESSED_SIZE_VALIDATION:
        validate_preprocessed_sample_sizes(output_dir)

    return count_preprocessed_samples(output_dir)
