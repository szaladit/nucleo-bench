# Evaluation Architecture

The evaluation module applies a trained model to the standardized evaluation dataset and produces quantitative and visual run artifacts.

## Evaluation Flow

```mermaid
graph TB
    dataset[Preprocessed Test Dataset] --> batches[Shape-compatible Batches]
    adapter[Model Input Adapter] --> batches
    checkpoint[Trained Model] --> inference[Inference Without Gradients]
    batches --> inference

    inference --> probability[Sigmoid Probabilities]
    inference --> distance[Optional Distance Map]
    probability --> threshold[Semantic Threshold Search]
    threshold --> semantic[Dice and IoU]
    threshold --> instances[Connected Components or Watershed]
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

- `evaluator.py`: batches samples, runs inference, selects the semantic prediction threshold, collects per-sample scores, selects visual examples, and coordinates output writing.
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

The model output is treated as a probability map after sigmoid activation. Evaluation performs an adaptive threshold search using mean Dice as the selection criterion. To keep this step practical on large tiled datasets, the search phase computes only semantic metrics. After the best threshold is selected, the evaluator computes the full metric set once.

Semantic-only models derive instance masks through connected components. Distance-map models derive instance masks through watershed using the semantic foreground and the predicted distance map. This means a comparison such as U-Net vs DistanceMap U-Net is really:

```text
U-Net + optimized semantic threshold + connected components
vs
DistanceMap U-Net + optimized semantic threshold + watershed
```

## Outputs

- `eval_metrics.csv`: per-sample semantic and available instance metrics.
- `threshold_search.csv`: semantic threshold candidates and their mean Dice/IoU values.
- `eval_resource_usage.csv`: evaluation resource measurements.
- `summary.json`: aggregate run values written by the main orchestrator.
- `eval_visuals/`: selected best and worst prediction comparisons.

## Related Documents

- [Postprocessing](postprocessing.md)
- [Training](training.md)
- [High-level architecture](highlevel_architecture.md)
- [Pipeline architecture](pipeline_architecture.md)
