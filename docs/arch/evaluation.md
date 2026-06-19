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
    probability --> metrics[Dice and IoU]
    probability --> ranking[Rank Best and Worst Samples]

    metrics --> csv[eval_metrics.csv]
    metrics --> summary[summary.json]
    ranking --> visuals[Evaluation Visuals]
```

## Components

- `evaluator.py`: batches samples, runs inference, collects per-sample scores, selects visual examples, and coordinates output writing.
- `metrics.py`: validates metric names and dispatches Dice and IoU calculations.
- `dice.py` and `iou.py`: implement individual segmentation metrics.
- `visualization.py`: renders original image, ground truth, prediction, and error overlays.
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

## Outputs

- `eval_metrics.csv`: per-sample Dice and IoU values.
- `eval_resource_usage.csv`: evaluation resource measurements.
- `summary.json`: aggregate run values written by the main orchestrator.
- `eval_visuals/`: selected best and worst prediction comparisons.

## Related Documents

- [Training](training.md)
- [High-level architecture](highlevel_architecture.md)
- [Pipeline architecture](pipeline_architecture.md)
