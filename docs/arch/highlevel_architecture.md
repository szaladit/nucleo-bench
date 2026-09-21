# High-Level Architecture

This document describes the project at experiment-framework level. At this level, the important idea is that multiple configurable pipelines produce standardized runs, and the comparison layer compares those runs.

## Experiment-Level Architecture

Each pipeline is a concrete experiment setup. The output of a pipeline is a standardized run directory.

```mermaid
graph LR
    p1[Pipeline A] --> r1[Run A]
    p2[Pipeline B] --> r2[Run B]
    p3[Pipeline C] --> r3[Run C]
    p4[Pipeline D] --> r4[Run D]
    p5[Pipeline E] --> r5[Run E]

    r1 --> compare[Run Comparison]
    r2 --> compare
    r3 --> compare
    r4 --> compare
    r5 --> compare

    compare --> metrics[Metric Ranking]
    compare --> plots[Comparison Plots]
    compare --> decision[Best Candidate Pipeline]
```

## Configurable Pipeline Concept

Each pipeline is built from the same conceptual slots. The concrete implementation of each slot can be changed through configuration.

```mermaid
graph LR
    config[Pipeline Config] --> dataset[Dataset Loader]
    config --> preprocess[Preprocessing]
    config --> model[Model Architecture]
    config --> train[Training Settings]
    config --> eval[Evaluation Settings]
    config --> postprocess[Postprocessing or Ensemble]

    dataset --> pipeline[Concrete Pipeline]
    preprocess --> pipeline
    model --> pipeline
    train --> pipeline
    eval --> pipeline
    postprocess --> pipeline

    pipeline --> run[Standardized Run]
```

## Standard Run Contract

Every pipeline should produce the same kind of run artifacts. This common contract is what makes independent pipelines comparable.

```mermaid
graph TB
    run[Standardized Run Directory]

    run --> config_json[config.json]
    run --> dataset_manifests[dataset_manifests.json]
    run --> checkpoint[checkpoint.pth]
    run --> train_metrics[train_metrics.csv]
    run --> eval_metrics[eval_metrics.csv]
    run --> test_metrics[test_metrics.csv]
    run --> threshold_search[threshold_search.csv]
    run --> resources[resource usage CSVs]
    run --> summary[summary.json]
    run --> visuals[eval_visuals and test_visuals]
    run --> plots[plots]

    config_json --> comparison[Comparison Tools]
    dataset_manifests --> comparison
    test_metrics --> comparison
    summary --> comparison
    visuals --> qualitative[Qualitative Inspection]
    plots --> qualitative
```

## Suggested Architecture Levels

- High-level architecture: experiment framework, pipelines, runs, comparison.
- Pipeline architecture: preprocess, train, eval, predict, and their artifact flow.
- Module architecture: concrete Python packages and files.
- Component architecture: replaceable implementations such as model registry entries, preprocessing variants, metrics, and ensemble strategies.
- Postprocessing architecture: semantic thresholding, connected components, watershed, and instance-mask extraction.
- Inference architecture: applying saved runs to new images and exporting prediction artifacts.

## Current Baseline Level

The current framework supports three local model baselines:

- `unet`: semantic U-Net, typically paired with connected-component instance extraction;
- `distancemap_unet`: U-Net-style model with semantic and distance-map branches, typically paired with watershed.
- `stardist`: instance-aware U-Net with object-probability and radial-distance branches, paired with polygon NMS.

These are defaults rather than hard-coded pairs: postprocessing is an independent saved pipeline component.

All baselines can be compared through the same run contract. The benchmark therefore compares complete pipelines, not only neural network architectures.
