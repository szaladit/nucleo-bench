import os

from config.sys_config import (
    DATASET_ROOT,
    GENERATED_SPLIT_RATIOS,
    GENERATED_SPLIT_SEED,
    PREPROCESSED_ROOT,
)
from datasets.dataset_loader import load_preprocessed_dataset, load_raw_dataset
from pipeline.preprocessing.preprocess_dataset import preprocess_dataset
from pipeline.preprocessing.tiling import TiledDataset
from utils.dataset_manifest import (
    build_run_dataset_manifest_snapshot,
    build_split_manifest,
    is_preprocessed_split_current,
    update_dataset_manifest,
    validate_preprocessed_split_policy,
)


def get_preprocess_requests(config, roles=("train", "eval", "test")):
    requests = []
    for role, config_key in (
        ("train", "train_dataset"),
        ("eval", "eval_dataset"),
        ("test", "eval_dataset"),
    ):
        if role in roles:
            requests.append((config[config_key], role, role))
    return requests


def load_pipeline_dataset(dataset_name, role, config=None):
    if config is not None:
        validate_preprocessed_split_policy(
            PREPROCESSED_ROOT,
            dataset_name,
            role,
            config,
        )
    return load_preprocessed_dataset(dataset_name, PREPROCESSED_ROOT, role)


class PreprocessingService:
    def __init__(self, config, output_paths, save_json):
        self.config = config
        self.output_paths = output_paths
        self.save_json = save_json

    def run(self, roles=("train", "eval", "test")):
        for dataset_name, current_split, role in get_preprocess_requests(
            self.config,
            roles=roles,
        ):
            raw_dataset = load_raw_dataset(
                dataset_name,
                DATASET_ROOT,
                role=role,
                split_strategy=self.config.get("split_strategy", "official"),
                split_ratios=GENERATED_SPLIT_RATIOS,
                split_seed=GENERATED_SPLIT_SEED,
            )
            dataset = raw_dataset
            if self.config["use_tiling"]:
                dataset = TiledDataset(
                    dataset,
                    tile_size=self.config["tile_size"],
                    stride=self.config["tile_stride"],
                )

            variants = (
                self.config["offline_augmentation_variants"]
                if role == "train" and self.config["use_augmentation"]
                else ["original"]
            )
            output_dir = os.path.join(
                PREPROCESSED_ROOT,
                dataset_name.lower(),
                current_split,
            )
            if is_preprocessed_split_current(
                PREPROCESSED_ROOT,
                dataset_name,
                current_split,
                self.config,
                role,
                variants,
                output_dir,
                raw_dataset,
            ):
                print(f"Preprocessed split is up to date: {dataset_name} {current_split}")
                print(f"Output directory: {output_dir}")
                print("Skipping preprocessing.\n")
                continue

            saved_count = preprocess_dataset(
                dataset,
                output_dir,
                variants=variants,
                progress_prefix=f"Preprocessing {dataset_name.title()} Dataset",
            )
            update_dataset_manifest(
                PREPROCESSED_ROOT,
                dataset_name,
                current_split,
                build_split_manifest(
                    self.config,
                    dataset_name,
                    current_split,
                    role,
                    variants,
                    output_dir,
                    saved_count,
                    raw_dataset,
                ),
            )
            print(f"Preprocessed split: {current_split}")
            print(f"Output directory: {output_dir}")
            print(f"Saved samples: {saved_count}\n")

    def save_manifest(self, roles):
        self.save_json(
            build_run_dataset_manifest_snapshot(
                PREPROCESSED_ROOT,
                get_preprocess_requests(self.config, roles=roles),
            ),
            self.output_paths["dataset_manifests"],
        )


def run_preprocessing(config, roles=("train", "eval", "test")):
    """Compatibility entry point for callers that do not need a run manifest."""
    PreprocessingService(config, {}, lambda data, path: None).run(roles)


