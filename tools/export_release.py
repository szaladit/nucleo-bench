import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    DATASET_MANIFESTS_FILENAME,
    PROJECT_NAME,
    RELEASE_NAME_PREFIX,
    RELEASES_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
)


CODE_DIRECTORIES = ["config", "models", "pipeline", "utils"]
CORE_DIR_NAME = "nucleo_core"
REQUIREMENTS = [
    "torch",
    "numpy",
    "Pillow",
    "opencv-python",
]


def read_json_if_exists(path):
    if not path.exists():
        return {}

    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def save_json(data, path):
    os.makedirs(path.parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as json_file:
        json.dump(data, json_file, indent=4, default=str)


def resolve_run_dir(run_arg):
    run_path = Path(run_arg)
    if run_path.is_dir():
        return run_path.resolve()

    candidate = Path(RUNS_ROOT) / run_arg
    if candidate.is_dir():
        return candidate.resolve()

    raise FileNotFoundError(f"Run directory not found: {run_arg}")


def resolve_release_dir(run_dir, name, output_dir):
    if output_dir:
        return Path(output_dir).resolve()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    release_name = name or f"{RELEASE_NAME_PREFIX}_{timestamp}"
    release_dir = Path(RELEASES_ROOT) / release_name

    if name:
        return release_dir.resolve()

    suffix = 2
    while release_dir.exists():
        release_dir = Path(RELEASES_ROOT) / f"{release_name}_{suffix}"
        suffix += 1

    return release_dir.resolve()


def copy_required_file(source, destination):
    if not source.exists():
        raise FileNotFoundError(f"Required release artifact is missing: {source}")

    os.makedirs(destination.parent, exist_ok=True)
    shutil.copy2(source, destination)


def copy_optional_file(source, destination):
    if not source.exists():
        return False

    os.makedirs(destination.parent, exist_ok=True)
    shutil.copy2(source, destination)
    return True


def copy_code_directory(source, destination):
    if not source.is_dir():
        raise FileNotFoundError(f"Required code directory is missing: {source}")

    shutil.copytree(
        source,
        destination,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"),
    )


def write_requirements(release_dir):
    requirements_path = release_dir / "requirements.txt"
    requirements_path.write_text("\n".join(REQUIREMENTS) + "\n", encoding="utf-8")


def write_launcher_config(release_dir):
    launcher_config = {
        "input": "",
        "output_dir": "",
        "threshold": None,
        "device": "",
        "recursive": False,
        "no_tiling": False,
    }
    save_json(launcher_config, release_dir / "config.json")


def create_release_output_roots(release_dir):
    os.makedirs(release_dir / "generated_files" / "predictions", exist_ok=True)


def write_launcher(release_dir):
    launcher = f'''import argparse
import json
import os
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
CORE_DIR = ROOT_DIR / "{CORE_DIR_NAME}"
MODEL_DIR = CORE_DIR / "model"
CONFIG_PATH = ROOT_DIR / "config.json"


def load_launcher_config():
    if not CONFIG_PATH.exists():
        return {{}}

    with open(CONFIG_PATH, encoding="utf-8") as config_file:
        return json.load(config_file)


def parse_args():
    config = load_launcher_config()
    parser = argparse.ArgumentParser(
        description="Run NucleoBench inference with the packaged model."
    )
    parser.add_argument("--input", default=config.get("input") or None, help="Input image file or directory.")
    parser.add_argument("--output-dir", default=config.get("output_dir") or None, help="Output directory.")
    parser.add_argument("--threshold", type=float, default=config.get("threshold"), help="Optional threshold override.")
    parser.add_argument("--device", default=config.get("device") or None, help="Optional device override, for example cpu or cuda.")
    parser.add_argument("--recursive", action="store_true", default=bool(config.get("recursive", False)), help="Search input directories recursively.")
    parser.add_argument("--no-tiling", action="store_true", default=bool(config.get("no_tiling", False)), help="Disable tiled inference.")
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.input:
        raise SystemExit("Missing input. Set it in config.json or pass --input path\\\\to\\\\image_or_folder.")

    os.chdir(ROOT_DIR)

    if str(CORE_DIR) not in sys.path:
        sys.path.insert(0, str(CORE_DIR))

    predict_args = ["predict.py", str(MODEL_DIR), "--input", args.input]
    if args.output_dir:
        predict_args.extend(["--output-dir", args.output_dir])
    if args.threshold is not None:
        predict_args.extend(["--threshold", str(args.threshold)])
    if args.device:
        predict_args.extend(["--device", args.device])
    if args.recursive:
        predict_args.append("--recursive")
    if args.no_tiling:
        predict_args.append("--no-tiling")

    from tools.predict import main as predict_main

    sys.argv = predict_args
    predict_main()


if __name__ == "__main__":
    main()
'''
    (release_dir / f"{PROJECT_NAME}.py").write_text(launcher, encoding="utf-8")


def write_release_readme(release_dir, run_dir, config, summary):
    model_name = config.get("model", "unknown")
    threshold = summary.get("prediction_threshold", "0.5 fallback")

    readme = f"""# {PROJECT_NAME} Inference Release

This folder is a portable {PROJECT_NAME} inference release exported from run `{run_dir.name}`.

## Contents

- `{PROJECT_NAME}.py`: Windows-friendly inference launcher.
- `config.json`: user-editable inference settings for the launcher.
- `{CORE_DIR_NAME}/`: packaged model, prediction tool, and code required by inference.
- `generated_files/predictions/`: default prediction output root.
- `requirements.txt`: minimal Python dependencies.
- `release_metadata.json`: export metadata.

## Model

- model: `{model_name}`
- default threshold: `{threshold}`

## Setup

Install dependencies in a Python environment with a PyTorch build suitable for the target machine.

```powershell
pip install -r requirements.txt
```

For CUDA builds, install PyTorch from the official PyTorch instructions for the target GPU and CUDA version.

## Run Prediction

From this release folder:

```powershell
py {PROJECT_NAME}.py --input path\\to\\image_or_folder
py {PROJECT_NAME}.py --input path\\to\\image_or_folder --output-dir predictions
py {PROJECT_NAME}.py --input path\\to\\image_or_folder --recursive
py {PROJECT_NAME}.py
```

The last command reads input and optional settings from `config.json`.

By default, outputs are written under `generated_files/predictions/Prediction_<timestamp>` inside this release folder.
The outputs contain semantic masks, instance masks, overlays, probability maps, and per-image metadata.
"""
    (release_dir / "README.md").write_text(readme, encoding="utf-8")


def export_release(run_dir, release_dir):
    if release_dir.exists():
        raise FileExistsError(f"Release directory already exists: {release_dir}")

    os.makedirs(release_dir, exist_ok=False)

    core_dir = release_dir / CORE_DIR_NAME
    model_dir = core_dir / "model"
    copied_optional_artifacts = []

    copy_required_file(run_dir / CHECKPOINT_FILENAME, model_dir / CHECKPOINT_FILENAME)
    copy_required_file(run_dir / CONFIG_SNAPSHOT_FILENAME, model_dir / CONFIG_SNAPSHOT_FILENAME)

    for filename in [SUMMARY_FILENAME, DATASET_MANIFESTS_FILENAME]:
        if copy_optional_file(run_dir / filename, model_dir / filename):
            copied_optional_artifacts.append(filename)

    for dirname in CODE_DIRECTORIES:
        copy_code_directory(ROOT_DIR / dirname, core_dir / dirname)

    tools_dir = core_dir / "tools"
    os.makedirs(tools_dir, exist_ok=True)
    copy_required_file(ROOT_DIR / "tools" / "predict.py", tools_dir / "predict.py")
    copy_optional_file(ROOT_DIR / "tools" / "__init__.py", tools_dir / "__init__.py")

    config = read_json_if_exists(run_dir / CONFIG_SNAPSHOT_FILENAME)
    summary = read_json_if_exists(run_dir / SUMMARY_FILENAME)

    write_requirements(release_dir)
    write_launcher_config(release_dir)
    create_release_output_roots(release_dir)
    write_launcher(release_dir)
    write_release_readme(release_dir, run_dir, config, summary)

    metadata = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project_name": PROJECT_NAME,
        "release_name": release_dir.name,
        "source_run": str(run_dir),
        "release_dir": str(release_dir),
        "model": config.get("model"),
        "train_dataset": config.get("train_dataset"),
        "eval_dataset": config.get("eval_dataset"),
        "launcher": f"{PROJECT_NAME}.py",
        "launcher_config": "config.json",
        "core_dir": CORE_DIR_NAME,
        "checkpoint": f"{CORE_DIR_NAME}/model/{CHECKPOINT_FILENAME}",
        "model_config": f"{CORE_DIR_NAME}/model/{CONFIG_SNAPSHOT_FILENAME}",
        "optional_artifacts": copied_optional_artifacts,
        "prediction_command": f"py {PROJECT_NAME}.py --input path\\to\\image_or_folder",
    }
    save_json(metadata, release_dir / "release_metadata.json")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Export a saved run as a portable inference release."
    )
    parser.add_argument(
        "run",
        help="Run ID under generated_files/runs or an explicit run directory.",
    )
    parser.add_argument(
        "--name",
        help=f"Release folder name under generated_files/releases. Defaults to {RELEASE_NAME_PREFIX}_<timestamp>.",
    )
    parser.add_argument(
        "--output-dir",
        help="Explicit release output directory. Overrides --name.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    run_dir = resolve_run_dir(args.run)
    release_dir = resolve_release_dir(run_dir, args.name, args.output_dir)

    export_release(run_dir, release_dir)

    print(f"Exported release: {release_dir}")
    print("Prediction command from the release folder:")
    print(f"py {PROJECT_NAME}.py --input path\\to\\image_or_folder")


if __name__ == "__main__":
    main()
