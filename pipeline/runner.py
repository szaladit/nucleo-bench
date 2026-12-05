import json
import os

import torch

from config.sys_config import GENERATED_SPLIT_RATIOS, GENERATED_SPLIT_SEED
from models.model_factory import apply_model_defaults, create_model, get_model_definition
from pipeline.contracts import TrainingResult
from pipeline.evaluation.metrics import INSTANCE_METRIC_NAMES, SEMANTIC_METRIC_NAMES
from pipeline.inference.resource_monitor import ResourceMonitor
from pipeline.evaluation.main import run_evaluation
from pipeline.preprocessing.main import (
    PreprocessingService,
    get_preprocess_requests,
    load_pipeline_dataset,
    run_preprocessing,
)
from pipeline.preprocessing.workspace import save_processing_snapshot
from pipeline.postprocessing.postprocessor import resolve_postprocessing_name
from pipeline.training.main import TrainingService
from pipeline.training.trainer import load_checkpoint
from pipeline.tiling import validate_tiling_config
from utils.run_paths import (
    CHECKPOINT_FILENAME,
    RUNS_ROOT,
    create_run_paths,
    get_dataset_code,
    get_model_code,
    get_pipeline_code,
    get_postprocessing_code,
    get_preprocessing_code,
    get_pipeline_type_code,
)
from utils.project_header import print_project_header


def normalize_modes(mode):
    if not isinstance(mode, list):
        raise TypeError("CONFIG['mode'] must be a list, for example ['train'] or ['all'].")

    requested = [item.lower() for item in mode]
    if "all" in requested:
        return ["preprocess", "train", "eval"]

    valid_modes = {"preprocess", "train", "eval"}
    unknown_modes = [item for item in requested if item not in valid_modes]
    if unknown_modes:
        available = ", ".join(sorted(valid_modes | {"all"}))
        raise ValueError(f"Unknown mode(s): {unknown_modes}. Available: {available}")

    return [item for item in ("preprocess", "train", "eval") if item in requested]


def print_evaluation_metric_info():
    print("Semantic metrics:", ", ".join(SEMANTIC_METRIC_NAMES))
    print(
        "Instance metrics:",
        f"{', '.join(INSTANCE_METRIC_NAMES)} when instance masks are available",
    )


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as json_file:
        json.dump(data, json_file, indent=4, default=float)


def summarize_values(values):
    if not values:
        return {"mean": "", "min": "", "max": ""}
    return {
        "mean": sum(values) / len(values),
        "min": min(values),
        "max": max(values),
    }


def build_run_summary(loss_stats, test_scores, config, eval_scores=None):
    summary = {
        f"loss_{stat_name}": loss_stats.get(stat_name, "")
        for stat_name in ("mean", "min", "max")
    }
    summary["pipeline_code"] = get_pipeline_code(config)
    summary["pipeline_type"] = get_pipeline_type_code(config)
    summary["train_dataset_code"] = get_dataset_code(config.get("train_dataset", ""))
    summary["eval_dataset_code"] = get_dataset_code(config.get("eval_dataset", ""))
    summary["preprocessing_code"] = get_preprocessing_code(config)
    summary["model_code"] = get_model_code(config)
    summary["postprocessing_code"] = get_postprocessing_code(config)
    summary["postprocessing"] = resolve_postprocessing_name(config)
    summary["model"] = config.get("model", "")

    metric_names = sorted({
        key.rsplit("_", 1)[0]
        for key in test_scores
        if key.endswith(("_mean", "_min", "_max"))
    })
    for name in metric_names:
        for stat_name in ("mean", "min", "max"):
            metric_key = f"{name}_{stat_name}"
            summary[metric_key] = test_scores.get(metric_key, "")

    summary["prediction_threshold"] = test_scores.get(
        "prediction_threshold",
        (eval_scores or {}).get("prediction_threshold", ""),
    )
    summary["threshold_selection_metric"] = test_scores.get(
        "threshold_selection_metric",
        (eval_scores or {}).get("threshold_selection_metric", ""),
    )
    for key, value in (eval_scores or {}).items():
        summary[f"eval_{key}"] = value
    return summary


def find_latest_checkpoint_run():
    if not os.path.isdir(RUNS_ROOT):
        raise FileNotFoundError(f"Runs directory not found: {RUNS_ROOT}")
    run_dirs = [
        os.path.join(RUNS_ROOT, name)
        for name in os.listdir(RUNS_ROOT)
        if os.path.isdir(os.path.join(RUNS_ROOT, name))
    ]
    checkpoint_runs = [
        run_dir
        for run_dir in run_dirs
        if os.path.exists(os.path.join(run_dir, CHECKPOINT_FILENAME))
    ]
    if not checkpoint_runs:
        raise FileNotFoundError(f"No checkpoint found in run directories under: {RUNS_ROOT}")
    return sorted(checkpoint_runs, key=os.path.basename)[-1]


def resolve_eval_checkpoint_path():
    checkpoint_path = os.path.join(find_latest_checkpoint_run(), CHECKPOINT_FILENAME)
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
    return checkpoint_path


def create_pipeline_model(config):
    return create_model(config)


def uses_instance_targets(config):
    return get_model_definition(config).capabilities.requires_instance_targets


def save_run_dataset_manifest_snapshot(config, output_paths, roles):
    PreprocessingService(config, output_paths, save_json).save_manifest(roles)


def create_run_plots(run_dir):
    from tools.plot_metrics import plot_run
    return plot_run(run_dir)


class PipelineRunner:
    """Reusable stage façade retained for compatibility and specialized use cases."""

    def __init__(self, config, output_paths=None, resource_monitor_cls=ResourceMonitor):
        self.config = dict(config)
        apply_model_defaults(self.config)
        validate_tiling_config(self.config)
        self.config.setdefault("split_ratios", dict(GENERATED_SPLIT_RATIOS))
        self.config.setdefault("split_seed", GENERATED_SPLIT_SEED)
        self.output_paths = output_paths or create_run_paths(self.config)
        self.resource_monitor_cls = resource_monitor_cls
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.preprocessing_service = PreprocessingService(
            self.config,
            self.output_paths,
            save_json,
        )
        save_processing_snapshot(self.config, self.output_paths)

    def close(self):
        self.preprocessing_service.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def preprocess(self, roles=("train", "eval", "test")):
        self.preprocessing_service.run(roles)
        self.save_manifest(roles)

    def save_manifest(self, roles):
        self.preprocessing_service.save_manifest(roles)

    def load_dataset(self, dataset_name, role):
        return load_pipeline_dataset(dataset_name, role, self.config)

    def create_model(self):
        if "train" in normalize_modes(self.config.get("mode", [])):
            from pipeline.training.reproducibility import seed_training

            seed_training(self.config["training_seed"])
        return create_pipeline_model(self.config)

    def train(self, model=None):
        if model is None:
            from pipeline.training.reproducibility import seed_training

            seed_training(self.config["training_seed"])
            model = self.create_model()
        train_dataset = self.load_dataset(self.config["train_dataset"], "train")
        return TrainingService(
            self.config,
            self.output_paths,
            self.resource_monitor_cls,
            self.device,
        ).run(
            model,
            train_dataset,
            self.create_model,
            summarize_values,
        )

    def evaluate(self, model, role="eval", prediction_threshold=None):
        dataset = self.load_dataset(self.config["eval_dataset"], role)
        phase_label = "Evaluation" if role == "eval" else "Test"
        dataset_label = "Eval" if role == "eval" else "Test"
        print(f"{phase_label} Started:")
        print(f"{dataset_label} dataset size: {len(dataset)}")
        return run_evaluation(
            model,
            dataset,
            self.device,
            self.output_paths,
            self.config,
            self.resource_monitor_cls,
            prediction_threshold=prediction_threshold,
            output_role=role,
        )

    def run(self):
        try:
            return self._run()
        finally:
            self.close()

    def _run(self):
        print_project_header()
        self.config["split_ratios"] = dict(GENERATED_SPLIT_RATIOS)
        self.config["split_seed"] = GENERATED_SPLIT_SEED
        self.config["mode"] = normalize_modes(self.config["mode"])
        modes = self.config["mode"]
        if self.config.get("image_preprocessing_enabled") is True and "preprocess" not in modes:
            modes.insert(0, "preprocess")
        eval_checkpoint_path = None
        if "eval" in modes and "train" not in modes:
            eval_checkpoint_path = resolve_eval_checkpoint_path()

        save_json(self.config, self.output_paths["config_snapshot"])
        print("Train dataset:", self.config["train_dataset"])
        print("Eval dataset:", self.config["eval_dataset"])
        print("Split strategy:", self.config.get("split_strategy", "official"))
        print("Mode:", ", ".join(modes))
        print("Model:", self.config["model"])
        print("Postprocessing:", resolve_postprocessing_name(self.config))
        print("Run output:", self.output_paths["run_dir"])
        if "train" in modes or "eval" in modes:
            print_evaluation_metric_info()
            print()

        if "preprocess" in modes:
            preprocess_roles = tuple(role for role in ("train", "eval") if role in modes)
            if not preprocess_roles:
                preprocess_roles = ("train", "eval", "test")
            self.preprocess(preprocess_roles)
            if "train" not in modes and "eval" not in modes:
                return None

        if "train" in modes or "eval" in modes:
            self.preprocessing_service.prepare_source()
            active_roles = tuple(role for role in ("train", "eval") if role in modes)
            self.save_manifest(active_roles)

        model = self.create_model()
        training_result = TrainingResult(
            checkpoint_path="",
            loss_stats=summarize_values([]),
        )
        if "train" in modes:
            model, training_result = self.train(model)
            if "eval" in modes:
                print()
        else:
            model = model.to(self.device)

        if "eval" in modes and "train" not in modes:
            load_checkpoint(model, eval_checkpoint_path, self.device)
            print("Loaded checkpoint:", eval_checkpoint_path)
            print()

        evaluation_result = None
        if "eval" in modes:
            evaluation_result = self.evaluate(model, role="eval")

        save_json(
            build_run_summary(
                training_result.loss_stats,
                {},
                self.config,
                evaluation_result.metrics if evaluation_result else {},
            ),
            self.output_paths["summary"],
        )
        create_run_plots(self.output_paths["run_dir"])
        print()
        print("End of run.")
        print()
        return evaluation_result
