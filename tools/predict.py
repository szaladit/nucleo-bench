import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import CONFIG
from models.input_adapter import DEFAULT_INPUT_ADAPTER
from models.model_factory import create_model
from pipeline.postprocessing.instance_extraction import probability_to_instances
from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    INSTANCE_MARKER_THRESHOLD,
    INSTANCE_MIN_SIZE,
    PREDICTION_NAME_PREFIX,
    PREDICTIONS_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
)
from pipeline.training.trainer import load_checkpoint
from utils.progress import format_elapsed, print_progress


SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
MODEL_DOWNSAMPLING_FACTOR = 4


def read_json_if_exists(path):
    if not path.exists():
        return {}

    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as json_file:
        json.dump(data, json_file, indent=4, default=float)


def resolve_run_dir(run_arg):
    run_path = Path(run_arg)
    if run_path.is_dir():
        return run_path

    candidate = Path(RUNS_ROOT) / run_arg
    if candidate.is_dir():
        return candidate

    raise FileNotFoundError(f"Run directory not found: {run_arg}")


def resolve_input_images(input_path, recursive=False):
    input_path = Path(input_path)
    if input_path.is_file():
        if input_path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
            raise ValueError(f"Unsupported image extension: {input_path.suffix}")
        return [input_path]

    if not input_path.is_dir():
        raise FileNotFoundError(f"Input path not found: {input_path}")

    iterator = input_path.rglob("*") if recursive else input_path.iterdir()
    images = [
        path
        for path in iterator
        if path.is_file() and path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
    ]
    return sorted(images)


def default_output_dir(run_dir):
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    return Path(PREDICTIONS_ROOT) / f"{PREDICTION_NAME_PREFIX}_{timestamp}"


def load_run_config(run_dir):
    config = dict(CONFIG)
    config.update(read_json_if_exists(run_dir / CONFIG_SNAPSHOT_FILENAME))
    return config


def resolve_threshold(run_dir, threshold_override):
    if threshold_override is not None:
        return float(threshold_override)

    summary = read_json_if_exists(run_dir / SUMMARY_FILENAME)
    threshold = summary.get("prediction_threshold", "")
    if threshold == "":
        return 0.5

    return float(threshold)


def load_rgb_image(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def pad_to_multiple(image, multiple):
    height, width = image.shape[:2]
    padded_height = ((height + multiple - 1) // multiple) * multiple
    padded_width = ((width + multiple - 1) // multiple) * multiple

    if padded_height == height and padded_width == width:
        return image, (height, width)

    padded = np.zeros((padded_height, padded_width, image.shape[2]), dtype=image.dtype)
    padded[:height, :width] = image
    return padded, (height, width)


def get_nuclei_logits(prediction):
    if isinstance(prediction, dict):
        return prediction["nuclei_logits"]

    return prediction


def get_distance_logits(prediction):
    if isinstance(prediction, dict):
        return prediction.get("distance_logits")

    return None


def predict_batch(model, images, device):
    tensors = [
        DEFAULT_INPUT_ADAPTER.prepare_image(image)
        for image in images
    ]
    batch = torch.stack(tensors).to(device)

    with torch.no_grad():
        output = model(batch)
        nuclei = torch.sigmoid(get_nuclei_logits(output)).cpu().numpy()[:, 0]
        distance_logits = get_distance_logits(output)
        distances = None
        if distance_logits is not None:
            distances = torch.sigmoid(distance_logits).cpu().numpy()[:, 0]

    return nuclei, distances


def tile_coordinates(image_shape, tile_size, stride):
    height, width = image_shape[:2]
    y_positions = list(range(0, max(height - tile_size + 1, 1), stride))
    x_positions = list(range(0, max(width - tile_size + 1, 1), stride))
    last_y = max(height - tile_size, 0)
    last_x = max(width - tile_size, 0)

    if y_positions[-1] != last_y:
        y_positions.append(last_y)
    if x_positions[-1] != last_x:
        x_positions.append(last_x)

    return [(y, x, tile_size, tile_size) for y in y_positions for x in x_positions]


def extract_tile(image, coord):
    y, x, tile_height, tile_width = coord
    tile = image[y:y + tile_height, x:x + tile_width]
    pad_height = tile_height - tile.shape[0]
    pad_width = tile_width - tile.shape[1]
    if pad_height <= 0 and pad_width <= 0:
        return tile

    return np.pad(tile, ((0, pad_height), (0, pad_width), (0, 0)), mode="constant")


def predict_full_image(model, image, device):
    padded, original_shape = pad_to_multiple(image, MODEL_DOWNSAMPLING_FACTOR)
    nuclei, distances = predict_batch(model, [padded], device)
    height, width = original_shape
    probability = nuclei[0][:height, :width]
    distance = distances[0][:height, :width] if distances is not None else None
    return probability, distance


def predict_tiled_image(model, image, device, tile_size, stride, batch_size):
    height, width = image.shape[:2]
    probability_sum = np.zeros((height, width), dtype=np.float32)
    weight_sum = np.zeros((height, width), dtype=np.float32)
    distance_sum = None

    coords = tile_coordinates(image.shape, tile_size, stride)
    for start in range(0, len(coords), batch_size):
        batch_coords = coords[start:start + batch_size]
        tiles = [extract_tile(image, coord) for coord in batch_coords]
        nuclei_batch, distance_batch = predict_batch(model, tiles, device)

        if distance_batch is not None and distance_sum is None:
            distance_sum = np.zeros((height, width), dtype=np.float32)

        for batch_index, coord in enumerate(batch_coords):
            y, x, tile_height, tile_width = coord
            target_height = min(tile_height, height - y)
            target_width = min(tile_width, width - x)

            probability_sum[y:y + target_height, x:x + target_width] += (
                nuclei_batch[batch_index][:target_height, :target_width]
            )
            weight_sum[y:y + target_height, x:x + target_width] += 1.0

            if distance_sum is not None:
                distance_sum[y:y + target_height, x:x + target_width] += (
                    distance_batch[batch_index][:target_height, :target_width]
                )

    weight_sum = np.maximum(weight_sum, 1.0)
    probability = probability_sum / weight_sum
    distance = distance_sum / weight_sum if distance_sum is not None else None
    return probability, distance


def build_instance_mask(probability, distance, threshold, config):
    min_area = int(config.get("instance_min_size", INSTANCE_MIN_SIZE))

    if distance is None:
        return probability_to_instances(
            probability,
            threshold,
            method="connected_components",
            min_area=min_area,
        )

    marker_threshold = float(config.get("instance_marker_threshold", INSTANCE_MARKER_THRESHOLD))
    return probability_to_instances(
        probability,
        threshold,
        method="watershed",
        distance_map=distance,
        marker_threshold=marker_threshold,
        min_area=min_area,
    )


def colorize_instance_mask(instance_mask):
    instance_mask = np.asarray(instance_mask)
    output = np.zeros((*instance_mask.shape, 3), dtype=np.uint8)

    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue
        color = np.array([
            (37 * instance_id) % 255,
            (97 * instance_id) % 255,
            (173 * instance_id) % 255,
        ], dtype=np.uint8)
        output[instance_mask == instance_id] = color

    return output


def overlay_semantic_mask(image, semantic_mask, alpha=0.45):
    output = image.astype(np.float32).copy()
    color = np.array([255, 60, 60], dtype=np.float32)
    mask = semantic_mask > 0
    output[mask] = (1.0 - alpha) * output[mask] + alpha * color
    return np.clip(output, 0, 255).astype(np.uint8)


def overlay_instance_mask(image, instance_mask, alpha=0.45):
    output = image.astype(np.float32).copy()
    colors = colorize_instance_mask(instance_mask).astype(np.float32)
    mask = instance_mask > 0
    output[mask] = (1.0 - alpha) * output[mask] + alpha * colors[mask]
    return np.clip(output, 0, 255).astype(np.uint8)


def count_instances(instance_mask):
    instance_ids = np.unique(instance_mask)
    return int(np.count_nonzero(instance_ids))


def safe_stem(path, root=None):
    path = Path(path)
    if root is not None and Path(root).is_dir():
        try:
            relative = path.relative_to(root)
            return "_".join(relative.with_suffix("").parts)
        except ValueError:
            pass

    return path.stem


def save_prediction_outputs(output_dir, stem, image, probability, distance, instance_mask, threshold, metadata):
    semantic_mask = (probability > threshold).astype(np.uint8) * 255
    probability_image = np.clip(probability * 255, 0, 255).astype(np.uint8)

    output_paths = {
        "semantic_mask": output_dir / "semantic_masks" / f"{stem}.png",
        "instance_mask": output_dir / "instance_masks" / f"{stem}.png",
        "overlay": output_dir / "overlays" / f"{stem}.png",
        "instance_overlay": output_dir / "instance_overlays" / f"{stem}.png",
        "probability_map": output_dir / "probability_maps" / f"{stem}.png",
        "metadata": output_dir / "metadata" / f"{stem}.json",
    }
    if distance is not None:
        output_paths["distance_map"] = output_dir / "distance_maps" / f"{stem}.png"

    for path in output_paths.values():
        os.makedirs(path.parent, exist_ok=True)

    Image.fromarray(semantic_mask).save(output_paths["semantic_mask"])
    Image.fromarray(instance_mask.astype(np.uint16)).save(output_paths["instance_mask"])
    Image.fromarray(overlay_semantic_mask(image, semantic_mask)).save(output_paths["overlay"])
    Image.fromarray(overlay_instance_mask(image, instance_mask)).save(output_paths["instance_overlay"])
    Image.fromarray(probability_image).save(output_paths["probability_map"])
    if distance is not None:
        Image.fromarray(np.clip(distance * 255, 0, 255).astype(np.uint8)).save(output_paths["distance_map"])

    instance_preview_path = output_dir / "instance_previews" / f"{stem}.png"
    os.makedirs(instance_preview_path.parent, exist_ok=True)
    Image.fromarray(colorize_instance_mask(instance_mask)).save(instance_preview_path)
    output_paths["instance_preview"] = instance_preview_path

    metadata = dict(metadata)
    metadata["outputs"] = {
        key: os.path.normpath(str(path))
        for key, path in output_paths.items()
    }
    save_json(metadata, output_paths["metadata"])


def predict_image(model, image, device, config, use_tiling):
    if use_tiling:
        return predict_tiled_image(
            model,
            image,
            device,
            tile_size=int(config["tile_size"]),
            stride=int(config["tile_stride"]),
            batch_size=int(config.get("eval_batch_size", config.get("train_batch_size", 1))),
        )

    return predict_full_image(model, image, device)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run inference with a saved training run checkpoint."
    )
    parser.add_argument("run", help="Run directory path or run ID containing checkpoint.pth and config.json.")
    parser.add_argument("--input", required=True, help="Input image file or directory.")
    parser.add_argument("--output-dir", default=None, help="Output directory. Defaults to generated_files/predictions/Prediction_<timestamp>.")
    parser.add_argument("--threshold", type=float, default=None, help="Optional semantic threshold override. Defaults to run summary prediction_threshold or 0.5.")
    parser.add_argument("--device", default=None, help="Optional device override, for example 'cpu' or 'cuda'.")
    parser.add_argument("--recursive", action="store_true", help="Search input directories recursively.")
    parser.add_argument("--no-tiling", action="store_true", help="Disable tiled inference and run each image at once.")
    return parser.parse_args()


def main():
    args = parse_args()
    run_dir = resolve_run_dir(args.run)
    input_path = Path(args.input)
    image_paths = resolve_input_images(input_path, recursive=args.recursive)
    if not image_paths:
        raise FileNotFoundError(f"No supported images found under: {input_path}")

    output_dir = Path(args.output_dir) if args.output_dir else default_output_dir(run_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    config = load_run_config(run_dir)
    threshold = resolve_threshold(run_dir, args.threshold)
    checkpoint_path = run_dir / CHECKPOINT_FILENAME
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    device = torch.device(args.device if args.device else ("cuda" if torch.cuda.is_available() else "cpu"))
    model = create_model(config).to(device)
    load_checkpoint(model, checkpoint_path, device)
    model.eval()

    use_tiling = bool(config.get("use_tiling", False)) and not args.no_tiling
    start_time = time.perf_counter()

    print("Predicting with run:", os.path.normpath(run_dir))
    print("Input images:", len(image_paths))
    print("Model:", config["model"])
    print("Device:", device)
    print("Threshold:", threshold)
    print("Tiled inference:", use_tiling)
    print("Output directory:", os.path.normpath(output_dir))
    print()

    postprocessing = "watershed" if config["model"] == "distancemap_unet" else "connected_components"
    summary_settings = {
        "model": config["model"],
        "threshold": threshold,
        "use_tiling": use_tiling,
        "tile_size": config.get("tile_size") if use_tiling else None,
        "tile_stride": config.get("tile_stride") if use_tiling else None,
        "postprocessing": postprocessing,
        "device": str(device),
    }

    results = []
    print_progress(0, len(image_paths), prefix="Prediction", suffix="Elapsed Time: 0.0s")
    for index, image_path in enumerate(image_paths, start=1):
        image = load_rgb_image(image_path)
        probability, distance = predict_image(model, image, device, config, use_tiling)
        instance_mask = build_instance_mask(probability, distance, threshold, config)
        stem = safe_stem(image_path, root=input_path if input_path.is_dir() else None)
        image_result = {
            "source_image": os.path.normpath(str(image_path)),
            "image_shape": list(image.shape),
            "instance_count": count_instances(instance_mask),
        }
        metadata = {
            **image_result,
            "run_dir": os.path.normpath(str(run_dir)),
            **summary_settings,
        }
        save_prediction_outputs(
            output_dir,
            stem,
            image,
            probability,
            distance,
            instance_mask,
            threshold,
            metadata,
        )
        results.append(image_result)
        print_progress(
            index,
            len(image_paths),
            prefix="Prediction",
            suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
        )

    save_json(
        {
            "run_dir": os.path.normpath(str(run_dir)),
            "input": os.path.normpath(str(input_path)),
            "output_dir": os.path.normpath(str(output_dir)),
            "threshold": threshold,
            "image_count": len(results),
            "settings": summary_settings,
            "results": results,
        },
        output_dir / "prediction_summary.json",
    )

    print()
    print("Created predictions:", os.path.normpath(output_dir))


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
