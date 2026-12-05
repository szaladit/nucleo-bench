import hashlib
import json
import os
from datetime import datetime

from pipeline.preprocessing.preprocess_dataset import count_preprocessed_samples
from config.sys_config import (
    DATASET_MANIFEST_FILENAME,
    DATASET_MANIFEST_VERSION,
    GENERATED_SPLIT_RATIOS,
    GENERATED_SPLIT_SEED,
)


MANIFEST_FILENAME = DATASET_MANIFEST_FILENAME
MANIFEST_VERSION = DATASET_MANIFEST_VERSION


def dataset_manifest_path(preprocessed_root, dataset_name):
    return os.path.join(preprocessed_root, dataset_name.lower(), MANIFEST_FILENAME)


def stable_json(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)


def sha256_json(data):
    return hashlib.sha256(stable_json(data).encode("utf-8")).hexdigest()


def unwrap_dataset_backend(dataset):
    return getattr(dataset, "backend", dataset)


def normalize_path(path):
    return os.path.normcase(os.path.normpath(path))


def file_metadata(path):
    stat = os.stat(path)
    return {
        "path": normalize_path(os.path.relpath(path)),
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }


def get_indexed_source_files(dataset, indices):
    backend = unwrap_dataset_backend(dataset)

    if hasattr(backend, "samples"):
        return [
            path
            for index in indices
            for path in backend.samples[index]
        ]

    if hasattr(backend, "image_dir") and hasattr(backend, "images"):
        image_paths = [
            os.path.join(backend.image_dir, backend.images[index])
            for index in indices
        ]
    else:
        return []

    if hasattr(backend, "label_dir"):
        label_paths = [
            os.path.join(
                backend.label_dir,
                backend.images[index].replace(".png", ".mat"),
            )
            for index in indices
        ]
        return image_paths + label_paths

    if hasattr(backend, "ann_dir"):
        annotation_paths = [
            os.path.join(
                backend.ann_dir,
                os.path.splitext(backend.images[index])[0] + ".xml",
            )
            for index in indices
        ]
        return image_paths + annotation_paths

    if hasattr(backend, "mask_dir"):
        mask_paths = [
            os.path.join(backend.mask_dir, backend.images[index])
            for index in indices
        ]
        instance_mask_paths = []
        if hasattr(backend, "instance_mask_dir"):
            instance_mask_paths = [
                os.path.join(backend.instance_mask_dir, backend.images[index])
                for index in indices
                if os.path.exists(os.path.join(backend.instance_mask_dir, backend.images[index]))
            ]
        return image_paths + mask_paths + instance_mask_paths

    return image_paths


def get_source_files(dataset):
    if hasattr(dataset, "get_source_files"):
        return dataset.get_source_files()

    if hasattr(dataset, "dataset") and hasattr(dataset, "indices"):
        return get_indexed_source_files(dataset.dataset, dataset.indices)

    backend = unwrap_dataset_backend(dataset)

    if hasattr(backend, "samples"):
        return [
            path
            for sample in backend.samples
            for path in sample
        ]

    if hasattr(backend, "image_dir") and hasattr(backend, "images"):
        image_paths = [
            os.path.join(backend.image_dir, filename)
            for filename in backend.images
        ]
    else:
        return []

    if hasattr(backend, "label_dir"):
        label_paths = [
            os.path.join(backend.label_dir, filename.replace(".png", ".mat"))
            for filename in backend.images
        ]
        return image_paths + label_paths

    if hasattr(backend, "ann_dir"):
        annotation_paths = [
            os.path.join(
                backend.ann_dir,
                os.path.splitext(filename)[0] + ".xml",
            )
            for filename in backend.images
        ]
        return image_paths + annotation_paths

    if hasattr(backend, "mask_dir"):
        mask_paths = [
            os.path.join(backend.mask_dir, filename)
            for filename in backend.images
        ]
        instance_mask_paths = []
        if hasattr(backend, "instance_mask_dir"):
            instance_mask_paths = [
                os.path.join(backend.instance_mask_dir, filename)
                for filename in backend.images
                if os.path.exists(os.path.join(backend.instance_mask_dir, filename))
            ]
        return image_paths + mask_paths + instance_mask_paths

    return image_paths


def build_source_metadata(dataset):
    source_files = sorted(
        {
            normalize_path(path)
            for path in get_source_files(dataset)
            if os.path.exists(path)
        }
    )
    return [file_metadata(path) for path in source_files]


def build_source_metadata_summary(dataset):
    source_metadata = build_source_metadata(dataset)
    sample_ids = [
        str(dataset.get_sample_id(index)) if hasattr(dataset, "get_sample_id") else str(index)
        for index in range(len(dataset))
    ]
    return {
        "source_file_count": len(source_metadata),
        "source_metadata_hash": sha256_json(source_metadata),
        "selected_sample_count": len(sample_ids),
        "selected_sample_ids_hash": sha256_json(sample_ids),
    }


def build_preprocess_fingerprint(config, dataset_name, split, role, variants, source_metadata_summary):
    from pipeline.image_processing.settings import preprocessing_settings

    fingerprint = {
        "dataset": dataset_name.lower(),
        "split": split,
        "role": role,
        "use_tiling": bool(config["use_tiling"]),
        "tiling_strategy": (
            str(config.get("tiling_strategy", "overlap_average"))
            if config["use_tiling"] else None
        ),
        "tile_size": int(config["tile_size"]) if config["use_tiling"] else None,
        "tile_stride": int(config["tile_stride"]) if config["use_tiling"] else None,
        "tile_output_size": (
            int(config.get("tile_output_size", config["tile_size"]))
            if config["use_tiling"] else None
        ),
        "tile_padding_mode": (
            str(config.get("tile_padding_mode", "constant"))
            if config["use_tiling"] else None
        ),
        "variants": list(variants),
        "split_strategy": config.get("split_strategy", "official"),
        "split_ratios": config.get("split_ratios", GENERATED_SPLIT_RATIOS),
        "split_seed": config.get("split_seed", GENERATED_SPLIT_SEED),
        "source_file_count": source_metadata_summary["source_file_count"],
        "source_metadata_hash": source_metadata_summary["source_metadata_hash"],
        "selected_sample_count": source_metadata_summary["selected_sample_count"],
        "selected_sample_ids_hash": source_metadata_summary["selected_sample_ids_hash"],
    }
    filters = preprocessing_settings(config)
    # Keep unfiltered legacy caches valid; active filters and their parameters
    # must change the fingerprint even when image IDs and geometry are equal.
    if filters["method"] != "none":
        fingerprint["image_filter"] = filters
    return fingerprint


def build_split_manifest(config, dataset_name, split, role, variants, output_dir, sample_count, source_dataset):
    source_metadata_summary = build_source_metadata_summary(source_dataset)
    fingerprint = build_preprocess_fingerprint(
        config,
        dataset_name,
        split,
        role,
        variants,
        source_metadata_summary,
    )
    return {
        "fingerprint": fingerprint,
        "fingerprint_hash": sha256_json(fingerprint),
        "artifact": {
            "output_dir": os.path.normpath(output_dir),
            "sample_count": int(sample_count),
            "created_at": datetime.now().isoformat(timespec="seconds"),
        },
    }


def load_dataset_manifest(preprocessed_root, dataset_name):
    path = dataset_manifest_path(preprocessed_root, dataset_name)
    if not os.path.exists(path):
        return {
            "manifest_version": MANIFEST_VERSION,
            "dataset": dataset_name.lower(),
            "splits": {},
        }

    with open(path, encoding="utf-8") as manifest_file:
        manifest = json.load(manifest_file)

    manifest.setdefault("manifest_version", MANIFEST_VERSION)
    manifest.setdefault("dataset", dataset_name.lower())
    manifest.setdefault("splits", {})
    return manifest


def save_dataset_manifest(preprocessed_root, dataset_name, manifest):
    path = dataset_manifest_path(preprocessed_root, dataset_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding="utf-8") as manifest_file:
        json.dump(manifest, manifest_file, indent=4)


def update_dataset_manifest(preprocessed_root, dataset_name, split, split_manifest):
    manifest = load_dataset_manifest(preprocessed_root, dataset_name)
    manifest["manifest_version"] = MANIFEST_VERSION
    manifest["dataset"] = dataset_name.lower()
    manifest.setdefault("splits", {})
    manifest["splits"][split] = split_manifest
    save_dataset_manifest(preprocessed_root, dataset_name, manifest)


def get_split_manifest(preprocessed_root, dataset_name, split):
    manifest = load_dataset_manifest(preprocessed_root, dataset_name)
    return manifest.get("splits", {}).get(split)


def validate_preprocessed_split_policy(preprocessed_root, dataset_name, split, config):
    from pipeline.image_processing.settings import preprocessing_settings

    split_manifest = get_split_manifest(preprocessed_root, dataset_name, split)
    if not split_manifest:
        raise FileNotFoundError(
            f"No preprocessing manifest exists for dataset '{dataset_name}' role '{split}'. "
            "Run preprocessing before training or evaluation."
        )

    fingerprint = split_manifest.get("fingerprint", {})
    expected = {
        "role": split,
        "split_strategy": config.get("split_strategy", "official"),
        "split_ratios": config.get("split_ratios", GENERATED_SPLIT_RATIOS),
        "split_seed": config.get("split_seed", GENERATED_SPLIT_SEED),
    }
    mismatches = [
        key
        for key, value in expected.items()
        if fingerprint.get(key) != value
    ]
    if fingerprint.get("image_filter", {"method": "none"}) != preprocessing_settings(config):
        mismatches.append("image_filter")
    if mismatches:
        raise FileNotFoundError(
            f"Preprocessed dataset '{dataset_name}' role '{split}' does not match the "
            f"configured split policy ({', '.join(mismatches)} differ). Run preprocessing again."
        )


def build_run_dataset_manifest_snapshot(preprocessed_root, requests):
    snapshot = {
        "manifest_version": MANIFEST_VERSION,
        "datasets": {},
        "datasets_by_role": {},
    }

    for dataset_name, split, role in requests:
        split_manifest = get_split_manifest(preprocessed_root, dataset_name, split)
        entry = {
            "dataset": dataset_name.lower(),
            "split": split,
            "manifest": split_manifest,
        }
        snapshot["datasets_by_role"].setdefault(role, []).append(entry)

    for role, entries in snapshot["datasets_by_role"].items():
        snapshot["datasets"][role] = entries[0] if len(entries) == 1 else entries

    return snapshot


def is_preprocessed_split_current(preprocessed_root, dataset_name, split, config, role, variants, output_dir, source_dataset):
    manifest = load_dataset_manifest(preprocessed_root, dataset_name)
    split_manifest = manifest.get("splits", {}).get(split)
    if not split_manifest:
        return False

    desired_fingerprint = build_preprocess_fingerprint(
        config,
        dataset_name,
        split,
        role,
        variants,
        build_source_metadata_summary(source_dataset),
    )
    if split_manifest.get("fingerprint_hash") != sha256_json(desired_fingerprint):
        return False

    expected_count = split_manifest.get("artifact", {}).get("sample_count")
    actual_count = count_preprocessed_samples(output_dir)
    return actual_count > 0 and expected_count == actual_count
