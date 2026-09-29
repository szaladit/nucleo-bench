"""Loading and validating reproducible benchmark configuration presets."""

from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path

from models.model_factory import apply_model_defaults, get_model_definition, validate_model_config
from pipeline.tiling import validate_tiling_config


PRESET_SCHEMA_VERSION = 1
BUILTIN_PRESET_ROOT = Path(__file__).resolve().parent / "benchmark_presets"
FIDELITY_LEVELS = {"internal_baseline", "reference_aligned", "native_reproduction"}


@dataclass(frozen=True)
class BenchmarkPreset:
    preset_id: str
    display_name: str
    model: str
    fidelity: str
    reference: dict
    config: dict
    source_path: Path

    def provenance(self):
        return {
            "schema_version": PRESET_SCHEMA_VERSION,
            "id": self.preset_id,
            "display_name": self.display_name,
            "model": self.model,
            "fidelity": self.fidelity,
            "reference": deepcopy(self.reference),
            "source_file": self.source_path.name,
            "modified": False,
        }


def _expect_nonempty_string(document, key, source_path):
    value = document.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Preset field '{key}' must be a non-empty string: {source_path}")
    return value.strip()


def load_benchmark_preset(path):
    source_path = Path(path).resolve(strict=True)
    if not source_path.is_file() or source_path.suffix.lower() != ".json":
        raise ValueError(f"Preset must be a JSON file: {source_path}")

    with source_path.open(encoding="utf-8") as input_file:
        document = json.load(input_file)
    if not isinstance(document, dict):
        raise TypeError(f"Preset must contain a JSON object: {source_path}")
    if document.get("schema_version") != PRESET_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported preset schema version in {source_path}; "
            f"expected {PRESET_SCHEMA_VERSION}."
        )

    preset_id = _expect_nonempty_string(document, "id", source_path)
    display_name = _expect_nonempty_string(document, "display_name", source_path)
    model = _expect_nonempty_string(document, "model", source_path).lower()
    get_model_definition(model)

    fidelity = _expect_nonempty_string(document, "fidelity", source_path)
    if fidelity not in FIDELITY_LEVELS:
        allowed = ", ".join(sorted(FIDELITY_LEVELS))
        raise ValueError(f"Unknown preset fidelity '{fidelity}'. Allowed values: {allowed}")

    reference = document.get("reference", {})
    if not isinstance(reference, dict):
        raise TypeError(f"Preset reference must be a JSON object: {source_path}")
    config = document.get("config")
    if not isinstance(config, dict):
        raise TypeError(f"Preset config must be a JSON object: {source_path}")
    if "model" in config and str(config["model"]).lower() != model:
        raise ValueError(f"Preset model and config.model disagree: {source_path}")

    config = deepcopy(config)
    config["model"] = model
    apply_model_defaults(config)
    validate_model_config(config)
    validate_tiling_config(config)
    return BenchmarkPreset(
        preset_id=preset_id,
        display_name=display_name,
        model=model,
        fidelity=fidelity,
        reference=deepcopy(reference),
        config=config,
        source_path=source_path,
    )


def discover_benchmark_presets(folder=BUILTIN_PRESET_ROOT):
    root = Path(folder).resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"Preset location is not a directory: {root}")
    return [load_benchmark_preset(path) for path in sorted(root.rglob("*.json"))]


def build_preset_config(preset, base_config):
    config = deepcopy(base_config)
    config.update(deepcopy(preset.config))
    config["_benchmark_preset"] = preset.provenance()
    return config
