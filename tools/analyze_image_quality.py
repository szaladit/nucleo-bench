import argparse
import csv
import os
from pathlib import Path

import numpy as np
from PIL import Image


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}
DEFAULT_OUTPUT_PATH = Path("generated_files/image_quality.csv")


def find_images(input_dir):
    input_dir = Path(input_dir)
    return sorted(
        path
        for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def rgb_to_saturation(rgb):
    rgb = rgb.astype(np.float32) / 255.0
    max_channel = rgb.max(axis=2)
    min_channel = rgb.min(axis=2)

    saturation = np.zeros_like(max_channel)
    nonzero = max_channel > 0
    saturation[nonzero] = (max_channel[nonzero] - min_channel[nonzero]) / max_channel[nonzero]
    return saturation


def analyze_image(path, tissue_threshold):
    image = np.array(Image.open(path).convert("RGB"))
    gray = image.mean(axis=2)
    saturation = rgb_to_saturation(image)

    tissue_mask = gray < tissue_threshold
    tissue_pixels = gray[tissue_mask]
    tissue_saturation = saturation[tissue_mask]

    row = {
        "image_path": str(path),
        "width": image.shape[1],
        "height": image.shape[0],
        "mean_brightness": float(gray.mean()),
        "contrast_std": float(gray.std()),
        "mean_saturation": float(saturation.mean()),
        "tissue_ratio": float(tissue_mask.mean()),
        "tissue_mean_brightness": "",
        "tissue_contrast_std": "",
        "tissue_mean_saturation": "",
    }

    if tissue_pixels.size:
        row.update({
            "tissue_mean_brightness": float(tissue_pixels.mean()),
            "tissue_contrast_std": float(tissue_pixels.std()),
            "tissue_mean_saturation": float(tissue_saturation.mean()),
        })

    return row


def write_csv(rows, output_path):
    if not rows:
        return

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="") as csv_file:
        fieldnames = [
            "image_path",
            "width",
            "height",
            "mean_brightness",
            "contrast_std",
            "mean_saturation",
            "tissue_ratio",
            "tissue_mean_brightness",
            "tissue_contrast_std",
            "tissue_mean_saturation",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze brightness, contrast, saturation, and tissue ratio for image files."
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Directory containing images to analyze.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output CSV path. Defaults to {DEFAULT_OUTPUT_PATH}.",
    )
    parser.add_argument(
        "--tissue-threshold",
        type=float,
        default=245.0,
        help="Pixels darker than this grayscale value are treated as tissue. Defaults to 245.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    image_paths = find_images(args.input_dir)

    if not image_paths:
        print(f"No supported image files found in: {args.input_dir}")
        return

    rows = [analyze_image(path, args.tissue_threshold) for path in image_paths]
    write_csv(rows, args.output)

    print(f"Analyzed images: {len(rows)}")
    print(f"Output CSV: {os.path.normpath(args.output)}")


if __name__ == "__main__":
    main()
