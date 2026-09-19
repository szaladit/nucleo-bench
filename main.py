import sys

from config import CONFIG
from pipeline.runner import (
    build_run_summary,
    create_pipeline_model,
    create_run_plots,
    get_preprocess_requests,
    load_pipeline_dataset,
    normalize_modes,
    print_evaluation_metric_info,
    run_preprocessing,
    save_json,
    save_run_dataset_manifest_snapshot,
    summarize_values,
    uses_instance_targets,
)
from pipeline.training.preflight import CudaMemoryError
from usecases.train_eval import TrainEvaluationUseCase

PipelineRunner = TrainEvaluationUseCase


def main():
    if len(sys.argv) > 1:
        raise ValueError(
            "main.py does not accept CLI arguments. Configure the run in config/usr_config.py."
        )
    return PipelineRunner(CONFIG).run()


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, CudaMemoryError) as error:
        print(f"Error: {error}")
        sys.exit(1)


__all__ = [
    "PipelineRunner",
    "build_run_summary",
    "create_pipeline_model",
    "create_run_plots",
    "get_preprocess_requests",
    "load_pipeline_dataset",
    "main",
    "normalize_modes",
    "print_evaluation_metric_info",
    "run_preprocessing",
    "save_json",
    "save_run_dataset_manifest_snapshot",
    "summarize_values",
    "uses_instance_targets",
]
