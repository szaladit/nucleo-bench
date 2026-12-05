import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from config import CONFIG
from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    PREDICTION_NAME_PREFIX,
    PREDICTIONS_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
)
from models.model_factory import apply_model_defaults, create_model
from pipeline.image_processing.settings import preprocessing_settings, processing_settings, diagnostics_settings, uses_otsu
from pipeline.export.metadata import save_json
from pipeline.export.main import count_instances, save_prediction_outputs
from pipeline.inference.image import predict_image_artifact
from pipeline.postprocessing.postprocessor import get_postprocessor, resolve_postprocessing_name
from pipeline.training.trainer import load_checkpoint
from utils.progress import format_elapsed, print_progress


SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


def read_json_if_exists(path):
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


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
    return sorted(
        path
        for path in iterator
        if path.is_file() and path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
    )


def load_run_config(run_dir):
    saved_config = read_json_if_exists(run_dir / CONFIG_SNAPSHOT_FILENAME)
    config = dict(CONFIG)
    config.update(saved_config)
    apply_model_defaults(config, source_config=saved_config)
    config["postprocessing"] = resolve_postprocessing_name(saved_config)
    return config


def resolve_threshold(run_dir, threshold_override):
    if threshold_override is not None:
        return float(threshold_override)
    summary = read_json_if_exists(run_dir / SUMMARY_FILENAME)
    threshold = summary.get(
        "eval_prediction_threshold",
        summary.get("prediction_threshold", ""),
    )
    return 0.5 if threshold == "" else float(threshold)


def default_output_dir():
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    return Path(PREDICTIONS_ROOT) / f"{PREDICTION_NAME_PREFIX}_{timestamp}"


def load_rgb_image(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def safe_stem(path, root=None):
    path = Path(path)
    if root is not None and Path(root).is_dir():
        try:
            return "_".join(path.relative_to(root).with_suffix("").parts)
        except ValueError:
            pass
    return path.stem


class PredictionUseCase:
    """Inference, automatic decoding, shared postprocessing, and export."""

    def run(
        self,
        run,
        input_path,
        output_dir=None,
        threshold_override=None,
        device_name=None,
        recursive=False,
        disable_tiling=False,
    ):
        run_dir = resolve_run_dir(run)
        input_path = Path(input_path)
        image_paths = resolve_input_images(input_path, recursive=recursive)
        if not image_paths:
            raise FileNotFoundError(f"No supported images found under: {input_path}")
        output_dir = Path(output_dir) if output_dir else default_output_dir()
        output_dir.mkdir(parents=True, exist_ok=True)

        print("PREDICTION_STAGE|load|started")
        config = load_run_config(run_dir)
        automatic_threshold = uses_otsu(config, resolve_postprocessing_name(config))
        if automatic_threshold and threshold_override is not None:
            raise ValueError("An Otsu run computes thresholds per image and cannot use a fixed threshold override.")
        threshold = resolve_threshold(run_dir, threshold_override)
        checkpoint_path = run_dir / CHECKPOINT_FILENAME
        if not checkpoint_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
        device = torch.device(device_name if device_name else ("cuda" if torch.cuda.is_available() else "cpu"))
        model = create_model(config).to(device)
        load_checkpoint(model, checkpoint_path, device)
        model.eval()
        use_tiling = bool(config.get("use_tiling", False)) and not disable_tiling
        postprocessor = get_postprocessor(config)
        postprocessing_name = resolve_postprocessing_name(config)
        print("PREDICTION_STAGE|load|completed")
        settings = {
            "model": config["model"],
            "image_filter": preprocessing_settings(config),
            "map_filter": processing_settings(config, "postprocessing"),
            "threshold_method": "otsu" if automatic_threshold else "fixed",
            "threshold": threshold,
            "threshold_overridden": threshold_override is not None,
            "use_tiling": use_tiling,
            "tiling_strategy": config.get("tiling_strategy") if use_tiling else None,
            "tile_size": config.get("tile_size") if use_tiling else None,
            "tile_stride": config.get("tile_stride") if use_tiling else None,
            "tile_output_size": config.get("tile_output_size") if use_tiling else None,
            "tile_padding_mode": config.get("tile_padding_mode") if use_tiling else None,
            "postprocessing": postprocessing_name,
            "device": str(device),
        }

        print("Predicting with run:", os.path.normpath(run_dir))
        print("Input images:", len(image_paths))
        print("Model:", config["model"])
        print("Device:", device)
        print("Threshold:", "Otsu per image" if automatic_threshold else threshold)
        print("Tiled inference:", use_tiling)
        print("Output directory:", os.path.normpath(output_dir))
        print()

        results = []
        start_time = time.perf_counter()
        print("PREDICTION_STAGE|predict|started")
        print_progress(0, len(image_paths), prefix="Prediction", suffix="Elapsed Time: 0.0s")
        for index, image_path in enumerate(image_paths, start=1):
            image = load_rgb_image(image_path)
            decoded = predict_image_artifact(
                model,
                image,
                device,
                config,
                use_tiling,
                index=index - 1,
            )
            segmentation = postprocessor.process(decoded, threshold, config)
            stem = safe_stem(image_path, root=input_path if input_path.is_dir() else None)
            diagnostics = {}
            for stage in ("preprocessing", "postprocessing"):
                analysis = diagnostics_settings(config, stage)
                if index > analysis["limit"] or not (analysis["save_histogram"] or analysis["save_feature_points"]):
                    continue
                from pipeline.image_processing import rgb, scalar

                processing = rgb if stage == "preprocessing" else scalar
                source = image if stage == "preprocessing" else decoded.probability_map
                diagnostics[stage] = processing.save_processing_diagnostics(
                    processing.apply_image_processing(source, config), config,
                    output_dir / "image_processing" / stage / stem,
                )
            image_result = {
                "source_image": os.path.normpath(str(image_path)),
                "image_shape": list(image.shape),
                "instance_count": count_instances(segmentation.instance_mask),
                **segmentation.metadata,
            }
            if diagnostics:
                image_result["image_processing_diagnostics"] = diagnostics
            save_prediction_outputs(
                output_dir,
                stem,
                image,
                decoded,
                segmentation,
                {**image_result, "run_dir": os.path.normpath(str(run_dir)), **settings},
            )
            results.append(image_result)
            print_progress(
                index,
                len(image_paths),
                prefix="Prediction",
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )

        print("PREDICTION_STAGE|predict|completed")
        print("PREDICTION_STAGE|export|started")
        save_json(
            {
                "run_dir": os.path.normpath(str(run_dir)),
                "input": os.path.normpath(str(input_path)),
                "output_dir": os.path.normpath(str(output_dir)),
                "threshold": threshold,
                "image_count": len(results),
                "settings": settings,
                "results": results,
            },
            output_dir / "prediction_summary.json",
        )
        print("PREDICTION_STAGE|export|completed")
        print()
        print("Created predictions:", os.path.normpath(output_dir))
        return output_dir


def run_prediction(**kwargs):
    return PredictionUseCase().run(**kwargs)


def parse_args():
    parser = argparse.ArgumentParser(description="Run prediction with a saved training run.")
    parser.add_argument("run", help="Run directory path or run ID containing checkpoint.pth and config.json.")
    parser.add_argument("--input", required=True, help="Input image file or directory.")
    parser.add_argument("--output-dir", default=None, help="Optional output directory.")
    parser.add_argument("--threshold", type=float, default=None, help="Optional ad-hoc semantic threshold override.")
    parser.add_argument("--device", default=None, help="Optional device override, for example 'cpu' or 'cuda'.")
    parser.add_argument("--recursive", action="store_true", help="Search input directories recursively.")
    parser.add_argument("--no-tiling", action="store_true", help="Disable tiled inference.")
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        return PredictionUseCase().run(
            run=args.run,
            input_path=args.input,
            output_dir=args.output_dir,
            threshold_override=args.threshold,
            device_name=args.device,
            recursive=args.recursive,
            disable_tiling=args.no_tiling,
        )
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
