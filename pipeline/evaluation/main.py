from config.sys_config import THRESHOLD_SELECTION_METRIC, VISUAL_SELECTION_METRIC
from pipeline.image_processing.settings import uses_otsu, diagnostics_settings
from pipeline.contracts import EvaluationResult
from pipeline.inference.runner import decode_dataset_predictions, run_dataset_inference
from pipeline.evaluation.metrics import METRIC_FUNCTIONS
from pipeline.evaluation.scoring import (
    create_metric_progress,
    score_predictions,
    summarize_metric_scores,
)
from pipeline.tuning.parameter_search import (
    select_best_threshold,
    summarize_threshold_search,
)
from pipeline.evaluation.visual_samples import (
    save_selected_visuals,
    select_best_worst_samples,
)
from pipeline.postprocessing.postprocessor import get_postprocessor
from utils.csv_logging import append_eval_metric_rows, append_threshold_search_rows
from utils.progress import print_progress


class EvaluationService:
    """Shared eval/test workflow with explicit threshold-selection policy."""

    def __init__(self, resource_monitor_cls):
        self.resource_monitor_cls = resource_monitor_cls

    def run(
        self,
        model,
        dataset,
        device,
        output_paths,
        config,
        prediction_threshold=None,
        output_role="eval",
    ):
        if output_role not in {"eval", "test"}:
            raise ValueError("Evaluation output_role must be 'eval' or 'test'.")
        if output_role == "test" and prediction_threshold is None:
            raise ValueError(
                "Test requires the prediction threshold selected during evaluation."
            )

        postprocessor = get_postprocessor(config)
        metric_names = list(METRIC_FUNCTIONS.keys())
        phase_label = "Evaluation" if output_role == "eval" else "Test"
        monitor = self.resource_monitor_cls(
            output_paths[f"{output_role}_resource_usage"],
            sample_interval=config["resource_sample_interval"],
            include_epoch=False,
        )
        monitor.start()
        raw_predictions = run_dataset_inference(
            model,
            dataset,
            device,
            batch_size=config.get("eval_batch_size", config.get("train_batch_size", 1)),
            phase_label=phase_label,
            monitor=monitor,
        )
        prediction_records = decode_dataset_predictions(raw_predictions, dataset, config)

        evaluated_thresholds = {}
        automatic_threshold = uses_otsu(config, postprocessor.name)
        selection_metric = "otsu_per_image" if automatic_threshold else THRESHOLD_SELECTION_METRIC
        if automatic_threshold:
            best_threshold = 0.5
            print("Using Otsu thresholding independently per image; global threshold search is skipped.")
        elif prediction_threshold is None:
            best_threshold, evaluated_thresholds = select_best_threshold(
                prediction_records,
                metric_names,
                VISUAL_SELECTION_METRIC,
                postprocessor,
                config,
            )
            print(
                f"Selected prediction threshold: {best_threshold} "
                f"by adaptive interval search on mean {THRESHOLD_SELECTION_METRIC}"
            )
        else:
            best_threshold = float(prediction_threshold)
            print(f"Using fixed prediction threshold: {best_threshold}")

        final_progress = create_metric_progress(len(prediction_records), "Final metrics")
        print_progress(
            0,
            final_progress["total"],
            prefix=final_progress["prefix"],
            suffix="Elapsed Time: 0.0s",
        )
        final_score = score_predictions(
            prediction_records,
            best_threshold,
            metric_names,
            VISUAL_SELECTION_METRIC,
            postprocessor,
            config,
            include_instance_metrics=True,
            progress_state=final_progress,
        )

        analysis = diagnostics_settings(config, "postprocessing")
        if analysis["save_histogram"] or analysis["save_feature_points"]:
            from pathlib import Path
            from pipeline.image_processing.scalar import apply_image_processing, save_processing_diagnostics

            root = Path(output_paths[f"{output_role}_metrics"]).parent / "image_processing" / "postprocessing" / output_role
            for record in prediction_records[:analysis["limit"]]:
                save_processing_diagnostics(
                    apply_image_processing(record.probability_map, config), config, root / f"sample_{record.index:06d}",
                )

        metrics = summarize_metric_scores(final_score["scores"])
        metrics["prediction_threshold"] = best_threshold
        metrics["threshold_selection_metric"] = selection_metric

        if config["save_eval_visuals"]:
            selections = select_best_worst_samples(
                final_score["sample_scores"],
                config["eval_visuals_limit"],
            )
            save_selected_visuals(
                model,
                dataset,
                device,
                selections,
                output_paths[f"{output_role}_visuals_dir"],
                best_threshold,
                config,
            )

        append_eval_metric_rows(
            final_score["rows"],
            output_paths[f"{output_role}_metrics"],
        )
        threshold_search_rows = summarize_threshold_search(
            evaluated_thresholds,
            metric_names,
        )
        if threshold_search_rows:
            append_threshold_search_rows(
                threshold_search_rows,
                output_paths["threshold_search"],
                metric_names,
            )
        monitor.stop(len(dataset))

        return EvaluationResult(
            metrics=metrics,
            prediction_threshold=best_threshold,
            threshold_selection_metric=selection_metric,
            output_role=output_role,
            threshold_search_rows=threshold_search_rows,
        )


def run_evaluation(
    model,
    dataset,
    device,
    output_paths,
    config,
    resource_monitor_cls,
    prediction_threshold=None,
    output_role="eval",
):
    return EvaluationService(resource_monitor_cls).run(
        model,
        dataset,
        device,
        output_paths,
        config,
        prediction_threshold=prediction_threshold,
        output_role=output_role,
    )
