# Benchmark Contract

This document defines the working contract for the thesis benchmark framework. It is intentionally a research and design document, not a final implementation spec.

## Thesis Goal

The thesis compares multiple nuclei segmentation pipelines on digitized H&E pathology images under controlled conditions. The goal is not to find a single universally best model, but to understand the accuracy, robustness, runtime, memory, and integration trade-offs between different segmentation approaches. The final goal is to design a custom segmentation pipeline for a specific, well-reasoned use case, and to justify that design with controlled benchmark evidence.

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

## Baseline Models

The current scope is model-centred: the six target model families will be integrated into the shared PyTorch framework while preserving model-native targets, losses, outputs, and required decoders. Exact native-pipeline reproduction is deferred. See `docs/decisions/0001-model-centred-benchmark-scope.md` for the governing decision.

Initial target baselines:

1. U-Net
   - Binary semantic nuclei segmentation.
   - Simple CNN baseline.

2. DistanceMap U-Net
   - U-Net-derived model that predicts a semantic nucleus mask and a distance-map representation.
   - Instance masks are derived from the distance-map branch with watershed postprocessing.
   - This is the first implemented instance-aware U-Net baseline and should stay close enough to U-Net to make the comparison meaningful.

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
- CPM17
- PanNuke
- MoNuSAC
- MoNuSeg
- NuInsSeg
- Lizard

For each selected dataset, record:

- image count
- tissue types
- annotation type
- official train/eval/test split as mapped by the project
- pixel size / MPP
- image dimensions
- license and access method
- nucleus classes
- instance mask format

## Split Policy

Use official splits whenever possible.

Current project behavior uses the role names `train`, `eval`, and `test` consistently. The eval role is used for threshold selection and other tuning; test is reserved for the final fixed-threshold measurement.

- `official`: PanNuke fold1/fold2/fold3 map to train/eval/test. CoNSeP and CPM17 retain their native test folder and split their native training folder into train/eval.
- `generated`: all native roles of each source dataset are recombined and split deterministically into group-aware 70/15/15 train/eval/test roles.
- datasets with no native roles use the deterministic 70/15/15 mechanism under either strategy;
- the fixed split seed is `42`;
- group IDs must not overlap between roles.

## Fixed Benchmark Conditions

The benchmark should keep these shared where possible:

- selected datasets
- train/evaluation/test sample policy
- hardware environment
- evaluation implementation
- metric definitions
- run artifact format
- logging structure
- patch size, initially `256 x 256`
- random seed strategy
- generated split policy
- dataset manifest and preprocessing-cache policy

The current development seed can be fixed. For final comparisons, use multiple seeds only if the compute budget makes it realistic.

The preprocessed dataset directory is treated as a reusable cache. Reproducibility comes from the saved run config and dataset manifests, not from storing a full private copy of every preprocessed dataset for every run. A preprocessing cache may be reused only when the stored dataset manifest matches the requested dataset, split, preprocessing, tiling, and source-file metadata.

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

### 1. Reference-aligned Model Benchmark

Each model runs in the shared PyTorch framework with documented official configuration choices followed as closely as practical. Model-defining targets, losses, outputs, and decoders stay coupled to the model.

Question:

```text
Under the shared benchmark protocol, what trade-off does each model family offer?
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
- SQ
- DQ
- TP / FP / FN

Detection / object level:

- precision, recall, and F1 can be derived from object-level TP / FP / FN when needed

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

Current implementation status:

- semantic Dice and IoU are implemented and summarized;
- instance AJI, PQ, SQ, DQ, TP, FP, and FN are implemented in evaluation;
- run summaries aggregate all available evaluation metrics;
- old runs may need reevaluation before instance metrics appear in their `summary.json` files;
- comparison reports must respect metric direction, for example higher AJI/PQ/SQ/DQ is better, while lower FP/FN/loss is better.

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
- result comparison,
- dataset manifest creation and cache validation.

Model-specific parts should remain swappable:

- model loading,
- preprocessing required by the method,
- prediction output representation,
- postprocessing.

## Next Decisions

1. Create a dataset inventory table for CoNSeP, CPM17, PanNuke, MoNuSeg, MoNuSAC, Lizard, and NuInsSeg.
2. Reevaluate representative old runs so their summaries contain the current instance metrics.
3. Decide how postprocessing parameters may be tuned without leaking evaluation-set information.
4. Add derived detection precision, recall, and F1 if they are useful for interpretation.
5. Keep U-Net and DistanceMap U-Net as the first controlled comparison pair.
6. Integrate CellViT in PyTorch while preserving its model-native dependencies; keep a native-release reproduction as future work.
7. Continue the official-checkout analysis for HoVer-Net and Cellpose; StarDist now has a documented reference-aligned PyTorch integration.
8. Define the common result object in code once at least two native instance pipelines have been examined.
9. Extend resource summaries if runtime, RAM, and GPU measurements are stable enough for thesis-level comparison.
