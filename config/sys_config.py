# Project identity used by exported inference releases.
PROJECT_NAME = "NucleoBench"
PROJECT_VERSION = "Vx.y"  # Replace with the concrete version, for example "V1.0", on a release branch.
PROJECT_AUTHOR = "Szaládi Tamás"
PROJECT_BUILD_DATE = "2026-09-16"  # Update when preparing a new application build or release.
RELEASE_NAME_PREFIX = f"{PROJECT_NAME}{PROJECT_VERSION}"

# Compact run naming metadata. Run folders use:
# <timestamp>_<pipeline_code>
# Pipeline code format: <train_dataset><eval_dataset><preprocess><model><postprocess>
DEFAULT_DATASET_CODE = "XX"
DEFAULT_PIPELINE_TYPE_CODE = "I"
DEFAULT_MODEL_CODE = "M"
DEFAULT_PREPROCESSING_CODE = "N"
DEFAULT_POSTPROCESSING_CODE = "N"
DATASET_CODE_BY_DATASET = {
    "all_dataset": "AD",
    "consep": "CS",
    "monuseg": "MS",
    "monusac": "MC",
    "cpm17": "CP",
    "pannuke": "PN",
    "lizard": "LZ",
    "nuinsseg": "NI",
}
PIPELINE_TYPE_BY_MODEL = {
    "unet": "S",
    "distancemap_unet": "D",
    "stardist": "I",
    "hovernet": "I",
    "cellpose": "I",
    "cellvit": "I",
}
MODEL_CODE_BY_MODEL = {
    "unet": "U",
    "distancemap_unet": "D",
    "stardist": "S",
    "hovernet": "H",
    "cellpose": "P",
    "cellvit": "C",
}
POSTPROCESSING_CODE_BY_NAME = {
    "connected_components": "C",
    "watershed": "W",
    "stardist": "S",
    "hovernet": "H",
    "cellpose": "P",
    "cellvit": "V",
}
DEFAULT_POSTPROCESSING_BY_MODEL = {
    "unet": "connected_components",
    "distancemap_unet": "watershed",
    "stardist": "stardist",
    "hovernet": "hovernet",
    "cellpose": "cellpose",
    "cellvit": "cellvit",
}

# Root directories used by the pipeline. These are system-level locations, not
# per-experiment choices.
DATASET_ROOT = "datasets/raw_datasets"
PREPROCESSED_ROOT = "generated_files/preprocessed_dataset"
RUNS_ROOT = "generated_files/runs"
QUEUES_ROOT = "generated_files/queues"
QUEUE_CONFIGS_ROOT = f"{QUEUES_ROOT}/config"
COMPARISONS_ROOT = "generated_files/compared_runs"
EXPORTED_RUNS_ROOT = "generated_files/exported_runs"
PREDICTIONS_ROOT = "generated_files/predictions"
RELEASES_ROOT = "generated_files/releases"
PREDICTION_NAME_PREFIX = "Prediction"

# A queue only schedules complete user-provided configs; it never adjusts
# training budgets between runs.
MAX_EXPERIMENT_QUEUE_SIZE = 10
EXPERIMENT_QUEUE_DEFINITION_FILENAME = "queue.json"
EXPERIMENT_QUEUE_STATUS_FILENAME = "status.json"

# Standard artifact filenames inside a run directory.
CONFIG_SNAPSHOT_FILENAME = "config.json"
TRAIN_METRICS_FILENAME = "train_metrics.csv"
EVAL_METRICS_FILENAME = "eval_metrics.csv"
TEST_METRICS_FILENAME = "test_metrics.csv"
THRESHOLD_SEARCH_FILENAME = "threshold_search.csv"
TRAIN_RESOURCE_USAGE_FILENAME = "train_resource_usage.csv"
EVAL_RESOURCE_USAGE_FILENAME = "eval_resource_usage.csv"
TEST_RESOURCE_USAGE_FILENAME = "test_resource_usage.csv"
SUMMARY_FILENAME = "summary.json"
DATASET_MANIFESTS_FILENAME = "dataset_manifests.json"
EVAL_VISUALS_DIRNAME = "eval_visuals"
TEST_VISUALS_DIRNAME = "test_visuals"
CHECKPOINT_FILENAME = "checkpoint.pth"

# Dataset-level preprocessing manifest settings.
DATASET_MANIFEST_FILENAME = "dataset_manifest.json"
DATASET_MANIFEST_VERSION = 3
ALL_DATASET_NAME = "all_dataset"

# Dataset split policy. Official mode preserves complete native splits and uses
# deterministic generated splits where a native eval/test role is absent.
SPLIT_STRATEGIES = {"official", "generated"}
GENERATED_SPLIT_RATIOS = {
    "train": 0.70,
    "eval": 0.15,
    "test": 0.15,
}
GENERATED_SPLIT_SEED = 42

# Expensive pixel-size validation can be enabled for debugging, but the normal
# release path validates file sets and counts only.
STRICT_PREPROCESSED_SIZE_VALIDATION = False

# Evaluation threshold-search defaults. The selected threshold is optimized on
# mean Dice, then the full metric set is computed once at that threshold.
VISUAL_SELECTION_METRIC = "dice"
THRESHOLD_SEARCH_MIN = 0.0
THRESHOLD_SEARCH_MAX = 1.0
THRESHOLD_SEARCH_DEPTH = 4
THRESHOLD_SELECTION_METRIC = "dice"

# Backward-compatible instance postprocessing defaults. New runs persist these
# values in their user configuration so eval, test, and prediction stay aligned.
INSTANCE_MARKER_THRESHOLD = 0.35
INSTANCE_MIN_SIZE = 8
WATERSHED_DISTANCE_THRESHOLD_RATIO = 0.4

# Default plot output directory inside a run.
PLOTS_DIRNAME = "plots"
PLOT_LOSS_SMOOTHING_WINDOW = 101
PLOT_LOSS_SMOOTHING_POLYORDER = 3

# Metric interpretation used by compare_runs.py.
RELATIVE_DELTA_EPS = 1e-8
LOWER_IS_BETTER_METRICS = {
    "loss",
    "loss_mean",
    "fn",
    "fn_mean",
    "fp",
    "fp_mean",
}
HIGHER_IS_BETTER_METRICS = {
    "aji",
    "aji_mean",
    "dice",
    "dice_mean",
    "dq",
    "dq_mean",
    "iou",
    "iou_mean",
    "pq",
    "pq_mean",
    "sq",
    "sq_mean",
    "tp",
    "tp_mean",
}

# Small set of headline metrics used for the automatic comparison summary.
COMPARE_KEY_METRICS = ["dice_mean", "iou_mean", "aji_mean", "pq_mean", "loss_mean"]
