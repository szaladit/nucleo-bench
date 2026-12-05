from config.sys_config import GENERATED_SPLIT_RATIOS, GENERATED_SPLIT_SEED
from pipeline.contracts import TrainingResult
from pipeline.runner import (
    PipelineRunner,
    build_run_summary,
    create_run_plots,
    normalize_modes,
    print_evaluation_metric_info,
    resolve_eval_checkpoint_path,
    save_json,
    summarize_values,
)
from pipeline.postprocessing.postprocessor import resolve_postprocessing_name
from pipeline.training.trainer import load_checkpoint
from utils.project_header import print_project_header


class TrainEvaluationUseCase(PipelineRunner):
    """Application boundary for preprocessing, training, and validation evaluation."""

    def _run(self):
        print_project_header()
        self.config["split_ratios"] = dict(GENERATED_SPLIT_RATIOS)
        self.config["split_seed"] = GENERATED_SPLIT_SEED
        self.config["mode"] = normalize_modes(self.config["mode"])
        modes = self.config["mode"]
        if self.config.get("image_preprocessing_enabled") is True and "preprocess" not in modes:
            modes.insert(0, "preprocess")
        checkpoint_path = None
        if "eval" in modes and "train" not in modes:
            checkpoint_path = resolve_eval_checkpoint_path()

        save_json(self.config, self.output_paths["config_snapshot"])
        print("Train dataset:", self.config["train_dataset"])
        print("Eval dataset:", self.config["eval_dataset"])
        print("Split strategy:", self.config.get("split_strategy", "official"))
        print("Mode:", ", ".join(modes))
        print("Model:", self.config["model"])
        print("Postprocessing:", resolve_postprocessing_name(self.config))
        print("Run output:", self.output_paths["run_dir"])
        if "train" in modes or "eval" in modes:
            print_evaluation_metric_info()
            print()

        if "preprocess" in modes:
            preprocess_roles = tuple(role for role in ("train", "eval") if role in modes)
            print("PIPELINE_STAGE|preprocess|started")
            self.preprocess(preprocess_roles or ("train", "eval", "test"))
            print("PIPELINE_STAGE|preprocess|completed")
            if "train" not in modes and "eval" not in modes:
                return None

        if "train" in modes or "eval" in modes:
            self.preprocessing_service.prepare_source()
            self.save_manifest(tuple(role for role in ("train", "eval") if role in modes))

        model = self.create_model()
        training_result = TrainingResult(checkpoint_path="", loss_stats=summarize_values([]))
        if "train" in modes:
            print("PIPELINE_STAGE|train|started")
            model, training_result = self.train(model)
            print("PIPELINE_STAGE|train|completed")
            if "eval" in modes:
                print()
        else:
            model = model.to(self.device)

        if checkpoint_path is not None:
            load_checkpoint(model, checkpoint_path, self.device)
            print("Loaded checkpoint:", checkpoint_path)
            print()

        evaluation_result = None
        if "eval" in modes:
            print("PIPELINE_STAGE|eval|started")
            evaluation_result = self.evaluate(model, role="eval")
            print("PIPELINE_STAGE|eval|completed")
        save_json(
            build_run_summary(
                training_result.loss_stats,
                {},
                self.config,
                evaluation_result.metrics if evaluation_result else {},
            ),
            self.output_paths["summary"],
        )
        create_run_plots(self.output_paths["run_dir"])
        print()
        print("End of run.")
        print()
        return evaluation_result


def run_train_evaluation(config, output_paths=None):
    return TrainEvaluationUseCase(config, output_paths=output_paths).run()
