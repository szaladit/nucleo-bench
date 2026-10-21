# Evaluation Architecture

The evaluator supports both eval and test, but they are intentionally separate operations. Normal experiment runs stop after eval; final test is launched explicitly for a selected run with `python -m usecases.test`.

## Evaluation Flow

```mermaid
graph TB
    eval[Preprocessed Eval Dataset] --> threshold[Semantic Threshold Search]
    dataset[Preprocessed Test Dataset] --> batches[Shape-compatible Batches]
    adapter[Model Input Adapter] --> batches
    checkpoint[Trained Model] --> inference[Inference Without Gradients]
    batches --> inference

    inference --> decoder[Model-specific Decoder]
    decoder --> probability[Nuclei Probabilities]
    inference --> distance[Optional Distance Map]
    threshold --> fixed[Selected Fixed Threshold]
    probability --> fixed
    fixed --> semantic[Dice and IoU]
    config[Saved Postprocessing Config] --> registry[Postprocessor Registry]
    registry --> instances[Configured Instance Reconstruction]
    fixed --> instances
    distance --> instances
    instances --> instance_metrics[AJI, PQ, SQ, DQ, TP, FP, FN]
    probability --> ranking[Rank Best and Worst Samples]

    semantic --> csv[eval_metrics.csv]
    instance_metrics --> csv
    semantic --> summary[summary.json]
    instance_metrics --> summary
    threshold --> threshold_csv[threshold_search.csv]
    ranking --> visuals[Evaluation Visuals]
```

## Components

- `evaluator.py`: batches samples, searches the threshold in eval mode, or evaluates test data with a supplied fixed threshold.
- `metrics.py`: defines semantic metric names and dispatches Dice and IoU calculations.
- `instance_metrics.py`, `aji.py`, and `pq.py`: calculate instance-level AJI, PQ, SQ, DQ, TP, FP, and FN when instance masks are available.
- `dice.py` and `iou.py`: implement individual segmentation metrics.
- `visualization.py`: renders original image, ground truth, prediction, error overlays, and distance-map panels when available.
- `resource_monitor.py`: records elapsed time and CPU, RAM, and optional GPU usage.

## Batch Handling

Evaluation groups samples only while their tensor shapes match. This supports datasets containing different image dimensions without attempting to stack incompatible samples. Gradients are disabled, so evaluation generally needs less GPU memory than training.

## Visual Selection

```mermaid
graph LR
    scores[Per-sample Scores] --> sort[Sort by Selected Metric]
    sort --> worst[Worst N]
    sort --> best[Best N]
    worst --> render[Render Comparison Panels]
    best --> render
```

The prediction threshold converts model probabilities into binary masks. Visual panels expose true positives, false positives, and false negatives for qualitative inspection.

## Threshold And Instance Handling

Model-specific decoders interpret raw outputs, including sigmoid or class-softmax probabilities and optional distance, radial, HV, flow or type maps. Eval performs a finite adaptive threshold search using mean Dice as the selection criterion. The selected threshold is frozen for test evaluation. Search omits instance metric calculation; native instance reconstruction can still be required to produce the semantic view. The full metric set is computed at the selected threshold. Normal eval does not automatically search NMS, marker thresholds or a PQ objective.

Instance masks are created by the explicitly configured postprocessor rather than a model-name check. Connected components consumes the thresholded semantic mask. Watershed additionally uses the predicted distance map when one exists, and otherwise falls back to a distance transform of the foreground mask. Typical default comparisons are therefore:

```text
U-Net + optimized semantic threshold + connected components
vs
DistanceMap U-Net + optimized semantic threshold + watershed
```

Because model and postprocessor are separate configuration dimensions, controlled combinations such as U-Net plus watershed are also supported and receive a distinct pipeline code.

The registry also provides StarDist polygon/NMS, HoVer-Net HV watershed, Cellpose flow reconstruction and CellViT HV reconstruction. These consume model-native auxiliary maps; component selection is restricted by representation compatibility. Their semantic mask is derived from reconstructed instances, whereas connected components and generic watershed return the directly thresholded semantic view.

## Measurement And Aggregation Contract

Evaluation scores each loaded dataset sample independently. Preprocessed tile datasets therefore produce tile-level results, including any overlap; whole-image assembly in prediction does not alter this evaluation unit. Reports must state sample unit/count, geometry, overlap and mask view.

The summary stores sample means, minima and maxima, including for TP/FP/FN. These are not pooled dataset counts. Mean PQ need not equal mean SQ multiplied by mean DQ. The current PQ matcher greedily matches one-to-one at strictly `IoU > 0.5`; the metric named AJI uses greedy one-to-one positive-IoU matching. Published or upstream numbers require matching these implementation conventions.

The resource monitor starts before inference and stops after search, scoring, optional visuals and output writing. Its elapsed time must not be reported as isolated model-forward time. Final runtime comparisons require explicit timing boundaries and consistent warm-up/device synchronization.

## Outputs

- `eval_metrics.csv`: per-sample eval metrics at the selected threshold.
- `test_metrics.csv`: per-sample test metrics at the fixed eval threshold.
- `threshold_search.csv`: eval threshold candidates and their mean Dice/IoU values.
- `eval_resource_usage.csv` and `test_resource_usage.csv`: resource measurements.
- `summary.json`: aggregate run values written by the main orchestrator.
- `eval_visuals/` and `test_visuals/`: selected best and worst prediction comparisons.

## Related Documents

- [Postprocessing](postprocessing.md)
- [Training](training.md)
- [High-level architecture](highlevel_architecture.md)
- [Pipeline architecture](pipeline_architecture.md)
