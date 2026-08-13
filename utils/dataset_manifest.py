import hashlib
import json
import os
from datetime import datetime

from preprocessing.preprocess_dataset import count_preprocessed_samples


MANIFEST_FILENAME = "dataset_manifest.json"
MANIFEST_VERSION = 1


def dataset_manifest_path(preprocessed_root, dataset_name):
    return os.path.join(preprocessed_root, dataset_name.lower(), MANIFEST_FILENAME)


def stable_json(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)


def sha256_json(data):
    return hashlib.sha256(stable_json(data).encode("utf-8")).hexdigest()


def build_preprocess_fingerprint(config, dataset_name, split, role, variants):
    return {
        "dataset": dataset_name.lower(),
        "split": split,
        "role": role,
        "use_tiling": bool(config["use_tiling"]),
        "tile_size": int(config["tile_size"]) if config["use_tiling"] else None,
        "tile_stride": int(config["tile_stride"]) if config["use_tiling"] else None,
        "variants": list(variants),
    }


def build_split_manifest(config, dataset_name, split, role, variants, output_dir, sample_count):
    fingerprint = build_preprocess_fingerprint(config, dataset_name, split, role, variants)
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


def is_preprocessed_split_current(preprocessed_root, dataset_name, split, config, role, variants, output_dir):
    manifest = load_dataset_manifest(preprocessed_root, dataset_name)
    split_manifest = manifest.get("splits", {}).get(split)
    if not split_manifest:
        return False

    desired_fingerprint = build_preprocess_fingerprint(config, dataset_name, split, role, variants)
    if split_manifest.get("fingerprint_hash") != sha256_json(desired_fingerprint):
        return False

    expected_count = split_manifest.get("artifact", {}).get("sample_count")
    actual_count = count_preprocessed_samples(output_dir)
    return actual_count > 0 and expected_count == actual_count
