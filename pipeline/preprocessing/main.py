import os
from pathlib import Path

from pipeline.image_processing.settings import diagnostics_settings, preprocessing_settings

from config.sys_config import (
    DATASET_ROOT,
    GENERATED_SPLIT_RATIOS,
    GENERATED_SPLIT_SEED,
    PREPROCESSED_ROOT,
)
from datasets.dataset_loader import load_preprocessed_dataset, load_raw_dataset
from pipeline.preprocessing.preprocess_dataset import preprocess_dataset
from pipeline.preprocessing.tiling import TiledDataset
from pipeline.preprocessing.source_copy import prepare_filtered_source
from pipeline.preprocessing.workspace import (
    FilteredDatasetWorkspace, save_processing_snapshot,
)
from pipeline.image_processing.rgb import (
    apply_image_processing, save_processing_diagnostics,
)
from utils.dataset_manifest import (
    build_run_dataset_manifest_snapshot,
    build_split_manifest,
    is_preprocessed_split_current,
    update_dataset_manifest,
    validate_preprocessed_split_policy,
)


class ImageProcessedDataset:
    """Compatibility array adapter; run workflows use the native source copy."""

    def __init__(self, dataset, config):
        preprocessing_settings(config)
        self.dataset = dataset
        self.config = dict(config)

    def __len__(self):
        return len(self.dataset)

    def __getitem__(self, index):
        image, mask = self.dataset[index]
        return apply_image_processing(image, self.config), mask

    def __getattr__(self, name):
        return getattr(self.dataset, name)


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
    root = PREPROCESSED_ROOT
    if config is not None:
        validate_preprocessed_split_policy(
            root,
            dataset_name,
            role,
            config,
        )
    return load_preprocessed_dataset(dataset_name, root, role)


class PreprocessingService:
    def __init__(self, config, output_paths, save_json):
        self.config = config
        self.output_paths = output_paths
        self.save_json = save_json
        self._workspace = None
        self._source_root = None

    @property
    def root(self):
        return PREPROCESSED_ROOT

    def close(self):
        if self._workspace is not None:
            self._workspace.close()
            self._workspace = None
            self._source_root = None

    def prepare_source(self):
        """Use one native source copy for the whole run, with or without filters."""
        if self._workspace is None:
            workspace = FilteredDatasetWorkspace(PREPROCESSED_ROOT)
            workspace.acquire()
            self._workspace = workspace
            workspace.reset()
            self._source_root = prepare_filtered_source(
                self.config, DATASET_ROOT, workspace.root / "raw_datasets",
                (self.config["train_dataset"], self.config["eval_dataset"]),
            )
        return self._source_root

    def run(self, roles=("train", "eval", "test")):
        source_root = self.prepare_source()
        save_processing_snapshot(self.config, self.output_paths)
        requests = get_preprocess_requests(self.config, roles=roles)
        for dataset_name, current_split, role in requests:
            raw_dataset = load_raw_dataset(
                dataset_name,
                source_root,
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
                self.root,
                dataset_name.lower(),
                current_split,
            )
            analysis = diagnostics_settings(self.config, "preprocessing")
            if analysis["save_histogram"] or analysis["save_feature_points"]:
                root = Path(self.output_paths.get("run_dir", output_dir)) / "image_processing" / "preprocessing" / dataset_name / role
                for index in range(min(len(raw_dataset), analysis["limit"])):
                    image, _ = raw_dataset[index]
                    save_processing_diagnostics(
                        image, self.config, root / f"sample_{index:06d}",
                    )
            if is_preprocessed_split_current(
                self.root,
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
                self.root,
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
                self.root,
                get_preprocess_requests(self.config, roles=roles),
            ),
            self.output_paths["dataset_manifests"],
        )


def run_preprocessing(config, roles=("train", "eval", "test")):
    """Compatibility entry point for callers that do not need a run manifest."""
    service = PreprocessingService(config, {}, lambda data, path: None)
    try:
        service.run(roles)
    finally:
        service.close()


