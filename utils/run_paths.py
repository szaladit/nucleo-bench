import os
import time

from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    DATASET_MANIFESTS_FILENAME,
    DATASET_ROOT,
    DATASET_CODE_BY_DATASET,
    DEFAULT_DATASET_CODE,
    DEFAULT_MODEL_CODE,
    DEFAULT_POSTPROCESSING_CODE,
    DEFAULT_PREPROCESSING_CODE,
    DEFAULT_PIPELINE_TYPE_CODE,
    EVAL_METRICS_FILENAME,
    EVAL_RESOURCE_USAGE_FILENAME,
    EVAL_VISUALS_DIRNAME,
    MODEL_CODE_BY_MODEL,
    PREPROCESSED_ROOT,
    PIPELINE_TYPE_BY_MODEL,
    RUNS_ROOT,
    SUMMARY_FILENAME,
    THRESHOLD_SEARCH_FILENAME,
    TRAIN_METRICS_FILENAME,
    TRAIN_RESOURCE_USAGE_FILENAME,
    TEST_METRICS_FILENAME,
    TEST_RESOURCE_USAGE_FILENAME,
    TEST_VISUALS_DIRNAME,
)
from pipeline.postprocessing.postprocessor import get_postprocessor


def get_dataset_code(dataset_name):
    return DATASET_CODE_BY_DATASET.get(str(dataset_name).lower(), DEFAULT_DATASET_CODE)


def get_pipeline_type_code(config):
    model_name = config.get("model", "").lower()
    return PIPELINE_TYPE_BY_MODEL.get(model_name, DEFAULT_PIPELINE_TYPE_CODE)


def get_model_code(config):
    model_name = config.get("model", "").lower()
    return MODEL_CODE_BY_MODEL.get(model_name, DEFAULT_MODEL_CODE)


def get_preprocessing_code(config):
    use_tiling = bool(config.get("use_tiling", False))
    use_augmentation = bool(config.get("use_augmentation", False))

    if use_tiling and use_augmentation:
        return "B"
    if use_tiling:
        return "T"
    if use_augmentation:
        return "A"
    return DEFAULT_PREPROCESSING_CODE


def get_postprocessing_code(config):
    try:
        return get_postprocessor(config).code
    except ValueError:
        return DEFAULT_POSTPROCESSING_CODE


def get_pipeline_code(config):
    return "".join([
        get_dataset_code(config.get("train_dataset", "")),
        get_dataset_code(config.get("eval_dataset", "")),
        get_preprocessing_code(config),
        get_model_code(config),
        get_postprocessing_code(config),
    ])


def create_run_paths(config=None):
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    if config is None:
        run_id = timestamp
    else:
        run_id = f"{timestamp}_{get_pipeline_code(config)}"

    run_dir = os.path.join(RUNS_ROOT, run_id)
    suffix = 1

    while os.path.exists(run_dir):
        run_dir = os.path.join(RUNS_ROOT, f"{run_id}_{suffix}")
        suffix += 1

    os.makedirs(run_dir, exist_ok=True)

    return {
        "run_dir": run_dir,
        "config_snapshot": os.path.join(run_dir, CONFIG_SNAPSHOT_FILENAME),
        "train_metrics": os.path.join(run_dir, TRAIN_METRICS_FILENAME),
        "eval_metrics": os.path.join(run_dir, EVAL_METRICS_FILENAME),
        "threshold_search": os.path.join(run_dir, THRESHOLD_SEARCH_FILENAME),
        "train_resource_usage": os.path.join(run_dir, TRAIN_RESOURCE_USAGE_FILENAME),
        "eval_resource_usage": os.path.join(run_dir, EVAL_RESOURCE_USAGE_FILENAME),
        "summary": os.path.join(run_dir, SUMMARY_FILENAME),
        "dataset_manifests": os.path.join(run_dir, DATASET_MANIFESTS_FILENAME),
        "eval_visuals_dir": os.path.join(run_dir, EVAL_VISUALS_DIRNAME),
        "test_metrics": os.path.join(run_dir, TEST_METRICS_FILENAME),
        "test_resource_usage": os.path.join(run_dir, TEST_RESOURCE_USAGE_FILENAME),
        "test_visuals_dir": os.path.join(run_dir, TEST_VISUALS_DIRNAME),
        "checkpoint": os.path.join(run_dir, CHECKPOINT_FILENAME),
    }
