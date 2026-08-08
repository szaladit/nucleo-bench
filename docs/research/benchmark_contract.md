# Benchmark Contract

This document defines the working contract for the thesis benchmark framework. It is intentionally a research and design document, not a final implementation spec.

## Thesis Goal

The thesis compares multiple nuclei segmentation pipelines on digitized H&E pathology images under controlled conditions. The goal is not to find a single universally best model, but to understand the accuracy, robustness, runtime, memory, and integration trade-offs between different segmentation approaches.

The expected research arc is:

```text
literature review
  -> segmentation pipeline overview
  -> comparability problem
  -> shared benchmark framework
  -> baseline pipeline comparison
  -> weakness and trade-off analysis
  -> custom modification or component combination
  -> controlled re-evaluation
```

## Baseline Pipelines

Initial target baselines:

1. U-Net
   - Binary semantic nuclei segmentation.
   - Simple CNN baseline.

2. Instance-based U-Net
   - U-Net-derived model or pipeline that produces instance masks.
   - Candidate representations: nucleus plus boundary, distance map, HV map, or watershed-ready maps.
   - Should stay close enough to U-Net to make the comparison meaningful.

3. StarDist
   - Instance segmentation with star-convex object representation.

4. HoVer-Net
   - Instance segmentation with horizontal/vertical maps.
   - Classification may be considered if the selected datasets support it.

5. Cellpose
   - Generalist cell segmentation baseline.
   - Interesting for generalization and integration comparison.

6. CellViT
   - Transformer-based modern nuclei segmentation/classification pipeline.
   - Important for accuracy vs resource trade-off.

## Dataset Set

Currently fixed:

- CoNSeP
- PanNuke

Third dataset candidate:

- MoNuSAC is the strongest current local candidate because it is already available in the workspace, has instance XML annotations, and is richer than MoNuSeg.

Still worth checking before final thesis lock-in:

- MoNuSeg
- NuInsSeg
- Lizard

For each selected dataset, record:

- image count
- tissue types
- annotation type
- official train/validation/test split
- pixel size / MPP
- image dimensions
- license and access method
- nucleus classes
- instance mask format

## Split Policy

Use official splits whenever possible.

Current project behavior:

- CoNSeP: `Train` for training, `Test` for evaluation.
- PanNuke: `train` for training, `validate` for evaluation.
- CPM17: `train` for training, `test` for evaluation.
- MoNuSeg: `Full`.
- MoNuSAC: `Full`.

Datasets with only a `Full` role must not be used as both training and evaluation data without an explicitly designed split policy. The current leakage guard should stay in place until a research-compatible split is chosen.

## Fixed Benchmark Conditions

The benchmark should keep these shared where possible:

- selected datasets
- train/validation/test samples
- hardware environment
- evaluation implementation
- metric definitions
- run artifact format
- logging structure
- patch size, initially `256 x 256`
- random seed strategy

The current development seed can be fixed. For final comparisons, use multiple seeds only if the compute budget makes it realistic.

## Allowed Pipeline Differences

Do not over-normalize the pipelines into the same artificial shape. Some model-specific components are part of the method.

Allowed to vary:

- preprocessing
- model architecture
- model configuration
- output representation
- postprocessing
- native inference path

Examples:

- HoVer-Net's HV postprocessing is part of HoVer-Net.
- StarDist's star-convex representation is part of StarDist.
- CellViT's instance postprocessing is part of CellViT.

## Benchmark Levels

### 1. Native Pipeline Benchmark

Each baseline runs with the preprocessing, model, and postprocessing that belong to the method or official implementation as much as practical.

Question:

```text
If each system receives the same task and datasets, what trade-off does it offer?
```

### 2. Controlled Component / Ablation Study

On a selected baseline, individual components can be varied.

Candidate ablations:

- raw RGB vs stain normalization
- no normalization vs Macenko
- no augmentation vs stain/color augmentation
- loss variants
- postprocessing variants
- input resolution or patch strategy

Question:

```text
Which component actually causes the performance difference?
```

## Common Internal Output Format

Every pipeline should eventually be convertible into a common internal result object:

```text
semantic_mask
instance_mask
class_map optional
metadata
```

Minimum meanings:

- `semantic_mask`: binary foreground/background nucleus mask.
- `instance_mask`: integer-labeled map where each nucleus has a unique ID.
- `class_map`: optional per-pixel or per-instance class information.
- `metadata`: dataset name, sample ID, source image path, model name, runtime data, and scale information when available.

Semantic-only models can produce `semantic_mask` first and derive `instance_mask` through postprocessing if that is part of the tested pipeline.

Instance models should expose their native instance output, then derive semantic masks from `instance_mask > 0` when semantic metrics are needed.

## Metrics

Semantic segmentation:

- Dice
- IoU

Instance segmentation:

- AJI
- PQ

Detection / object level:

- precision
- recall
- F1

Computational performance:

- inference time
- patch/sec or images/sec
- full dataset processing time
- peak GPU VRAM
- model parameter count
- model file size when useful

Generalization:

- per-dataset performance
- cross-dataset degradation if introduced later

Stability:

- mean and standard deviation across seeds if feasible

Integration should be documented qualitatively, not collapsed into a fake numeric score.

## Better Pipeline Definition

Avoid a hand-made weighted score such as:

```text
0.4 * Dice + 0.3 * PQ + 0.2 * speed + 0.1 * memory
```

Use a multi-dimensional, Pareto-style interpretation instead.

Possible outcomes:

- one model has the best PQ,
- another is faster,
- another uses less VRAM,
- another generalizes better,
- another is easier to integrate.

The thesis should be able to conclude that different pipelines are preferable in different deployment situations.

## Physical Scale

The patch size is currently fixed in pixels, but `256 x 256` pixels may represent different physical tissue areas across datasets.

Before final benchmarking, record:

- MPP per dataset,
- magnification or scanner scale if available,
- whether resampling is needed,
- the chosen reference scale if resampling is introduced.

Do not silently mix physical scales without documenting the decision.

## Deployment Context

The target clinical deployment is not an embedded low-power device.

Realistic deployment options:

- local GPU workstation,
- institutional GPU server,
- central inference server,
- cloud processing.

A typical architecture:

```text
pathologist workstation
  -> WSI viewer
  -> hospital/server API
  -> GPU inference
  -> segmentation result
  -> viewer integration
```

This justifies measuring runtime, VRAM, WSI overhead, patch extraction, postprocessing, and integration complexity alongside accuracy.

## Implementation Direction

The code should evolve toward a modular benchmark framework:

```text
preprocess(image)
predict(image)
postprocess(prediction)
evaluate(prediction, ground_truth)
```

The shared parts should be:

- dataset handling,
- benchmark sample selection,
- metric implementations,
- run logging,
- artifact format,
- result comparison.

Model-specific parts should remain swappable:

- model loading,
- preprocessing required by the method,
- prediction output representation,
- postprocessing.

## Next Decisions

1. Finalize the third dataset.
2. Create a dataset inventory table.
3. Define the instance U-Net pipeline precisely.
4. Decide the first instance metrics to implement.
5. Check official implementations for StarDist, HoVer-Net, Cellpose, and CellViT.
6. Define the common result object in code.
7. Extend run summaries for instance and resource metrics.
8. Only then start the full multi-baseline benchmark implementation.
