import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.sys_config import MAX_EXPERIMENT_QUEUE_SIZE, QUEUE_CONFIGS_ROOT


def resolve_queue_config_path(value, require_existing=False):
    path = Path(value)
    if path.parent == Path("."):
        if path.suffix.lower() != ".json":
            path = path.with_suffix(".json")
        path = Path(QUEUE_CONFIGS_ROOT) / path
    if require_existing and not path.is_file():
        raise FileNotFoundError(f"Queue config not found: {path}")
    return path


def save_run_config(path, config):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f"{path.name}.tmp")
    with temporary_path.open("w", encoding="utf-8") as output_file:
        json.dump(config, output_file, indent=4, default=float)
        output_file.write("\n")
    os.replace(temporary_path, path)


def load_run_config(name_or_path):
    path = resolve_queue_config_path(name_or_path, require_existing=True)
    with path.open(encoding="utf-8") as input_file:
        config = json.load(input_file)
    if not isinstance(config, dict):
        raise TypeError(f"Saved run config must be a JSON object: {path}")
    return path, config


def create_template(name_or_path):
    # The editable user config is needed only while creating a new template.
    # Executing an existing queue therefore depends solely on its saved configs.
    from config import CONFIG

    path = resolve_queue_config_path(name_or_path)
    save_run_config(path, deepcopy(CONFIG))
    print(f"Saved current user config: {path}")


def build_queue(config_names_or_paths):
    from pipeline.queueing import ExperimentQueue, ExperimentSpec

    if not 1 <= len(config_names_or_paths) <= MAX_EXPERIMENT_QUEUE_SIZE:
        raise ValueError(
            f"Provide between 1 and {MAX_EXPERIMENT_QUEUE_SIZE} saved run configs."
        )
    experiments = []
    for name_or_path in config_names_or_paths:
        path, config = load_run_config(name_or_path)
        experiments.append(ExperimentSpec(name=path.stem, config=config))
    return ExperimentQueue(
        name=" + ".join(experiment.name for experiment in experiments),
        experiments=experiments,
    )


def run_queue(config_names_or_paths):
    from pipeline.queueing import ExperimentQueueExecutionError

    queue = build_queue(config_names_or_paths)
    print(f"Experiment queue: {queue.name}")
    print(f"Queued runs: {len(queue.experiments)}")
    print()
    try:
        result = queue.run()
    except ExperimentQueueExecutionError as error:
        print(f"Queue failed: {error}")
        for run in error.result.runs:
            print(f"- {run.name}: {run.status}{f' ({run.run_dir})' if run.run_dir else ''}")
        print(f"Queue state: {error.result.queue_dir}")
        return 1
    print(f"Queue finished with status: {result.status}")
    for run in result.runs:
        print(f"- {run.name}: {run.status}{f' ({run.run_dir})' if run.run_dir else ''}")
    print(f"Queue state: {result.queue_dir}")
    return 0


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create or sequentially execute a NucleoBench experiment queue."
    )
    parser.add_argument(
        "config_files",
        nargs="*",
        help=(
            f"One to {MAX_EXPERIMENT_QUEUE_SIZE} saved config names, or explicit JSON paths, "
            "in execution order."
        ),
    )
    parser.add_argument(
        "--create-template",
        metavar="NAME_OR_PATH",
        help="Save the complete current usr_config.py. A bare name uses the default queue config folder.",
    )
    args = parser.parse_args()
    if bool(args.config_files) == bool(args.create_template):
        parser.error(
            f"Provide either 1-{MAX_EXPERIMENT_QUEUE_SIZE} CONFIG_FILE values or "
            "--create-template NAME_OR_PATH."
        )
    if len(args.config_files) > MAX_EXPERIMENT_QUEUE_SIZE:
        parser.error(f"At most {MAX_EXPERIMENT_QUEUE_SIZE} config files can be queued.")
    return args


def main():
    args = parse_args()
    if args.create_template:
        create_template(args.create_template)
        return 0
    return run_queue(args.config_files)


if __name__ == "__main__":
    raise SystemExit(main())
