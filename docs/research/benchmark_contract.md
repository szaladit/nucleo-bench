# Benchmark Contract

This document defines the working contract for the thesis benchmark framework. It is intentionally a research and design document, not a final implementation spec.

Code review baseline: 2026-10-21. Implemented mechanisms and final-study requirements are distinguished below; integration does not establish reproduction fidelity or a completed comparative benchmark.

## Thesis Goal

The thesis compares multiple nuclei segmentation pipelines on digitized H&E pathology images under controlled conditions. The goal is not to find a single universally best model, but to understand the accuracy, robustness, runtime, memory, and integration trade-offs between different segmentation approaches. The independently designed system is NucleoBench itself: a modular framework that trains, evaluates, compares, and releases segmentation pipelines. Its final design outcome is a set of task-specific pipeline profiles selected and justified by controlled benchmark evidence rather than one artificially universal custom pipeline.

The expected research arc is:

```text
literature review
  -> segmentation pipeline overview
  -> comparability problem
  -> shared benchmark framework
  -> baseline pipeline comparison
  -> weakness and trade-off analysis
  -> task and deployment requirement definition
  -> task-specific pipeline selection or compatible modification
  -> controlled re-evaluation and release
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
   - A segmentation-only reference-aligned PyTorch integration is available with official `original` and `fast` tensor geometry, NP/HV targets and losses, and HoVer-style watershed reconstruction.
   - The first reproduction target is the official PyTorch CoNSeP result: Dice `0.8504`, PQ `0.5464`, and AJI `0.6009` under matched conditions.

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
- compatible input/output geometry: initially `256 x 256` for full-output models, with documented model-native exceptions
- random seed strategy
- generated split policy
- dataset manifest and preprocessing-cache policy

The current development seed can be fixed. For final comparisons, use multiple seeds only if the compute budget makes it realistic.

The fixed split seed does not establish a fixed training seed. Record initialization, data-order and backend determinism separately. The current trainer saves the final configured epoch; validation-based best-checkpoint selection must not be claimed without a separate implementation and evidence. Training budget, pretraining and checkpoint policy must be declared before the final comparison.

HoVer-Net requires native cropped-output geometry: `fast` uses 256→164 and `original` uses 270→80. Its `center_valid` strategy must use a stride no larger than the valid output. Full-output models normally use `overlap_average`. Record tile size, output size, stride, padding and scored field of view together rather than requiring one invalid geometry for every model.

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

### 3. Task-Oriented Pipeline and Release Study

Benchmark results are interpreted against explicit task requirements instead of being collapsed into one global ranking. Candidate profiles include:

- fast semantic segmentation when a binary nuclei foreground mask is sufficient;
- balanced instance segmentation for counting and morphology under moderate resource limits;
- accuracy-oriented instance segmentation for dense or touching nuclei;
- typed-nuclei segmentation when compatible class annotations are available;
- generalist or cross-dataset segmentation when robustness is more important than in-domain peak accuracy.

Each selected profile must define its required output, target dataset or domain, resource constraints, complete preprocessing and postprocessing path, checkpoint, decision thresholds, measured evidence, and known limitations. A profile is a reproducible configuration of NucleoBench, not a claim that its selected model is universally best.

Question:

```text
Which validated pipeline best satisfies the requirements of each defined task profile?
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

Instance models should expose their native instance output, then derive semantic masks from `instance_mask > 0` when semantic metrics are needed. When a model also has a native nuclei-probability or binary branch, the framework should distinguish:

- `native_semantic_mask`: thresholded directly from the model's semantic branch;
- `instance_derived_semantic_mask`: derived from the final instance result as `instance_mask > 0`.

These views may differ because instance reconstruction can remove candidates, split objects, or alter boundaries. They must not be mixed silently in evaluation or release metadata. Adding a new semantic-only head to an instance model is a separate model variant and requires its own training and benchmark evidence; it is not required merely to expose a common semantic result.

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

- model forward time
- decoding and postprocessing time
- end-to-end inference time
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

### Measurement Unit And Metric Variant

Dataset evaluation scores each loaded sample independently. With a preprocessed tile dataset, this is tile-level evaluation, including overlapping tiles; whole-image inference stitching does not make these scores whole-image results. Reports must state sample unit, count, geometry, overlap and aggregation. Do not treat overlapping tiles as independent patients or source images.

`summarize_metric_scores` stores arithmetic sample means, minima and maxima. This also applies to TP/FP/FN: their means are not dataset totals. Mean PQ is not generally the product of mean SQ and mean DQ. If global counts or pooled object scores are needed, derive and label them separately from per-sample CSV records.

The current PQ matcher uses greedy one-to-one matching at strictly `IoU > 0.5`. The metric stored as AJI uses greedy one-to-one positive-IoU matching and includes unmatched object areas in the denominator. Do not assume this variant equals an upstream AJI implementation or optimal-assignment AJI+. Empty reference and prediction maps receive a perfect score in the current semantic and instance metric implementations. Match these conventions before comparing published values.

### Validation And Timing Boundary

The automatic eval path selects the probability threshold by adaptive finite search on mean Dice. It does not automatically optimize NMS, marker thresholds or PQ; the generic parameter-search utility is not evidence that these are wired into normal eval. Test requires the frozen validation threshold. Any additional search must declare its candidates, criterion and budget and use eval data only.

Suppressing instance metric output does not necessarily avoid reconstruction: native StarDist/HV/flow postprocessors derive their semantic mask from reconstructed instances. Current U-Net/watershed semantic masks instead come directly from thresholding the probability map. These are different semantic views and must be identified in comparisons.

The eval resource monitor surrounds inference, threshold search, final scoring and optional visualization. Its elapsed time is not isolated model-forward latency. Separate measurement boundaries and verify warm-up, GPU synchronization and peak-memory semantics before making final runtime or VRAM comparisons.

## Task-Oriented Pipeline Selection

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

The thesis should conclude which pipelines are preferable for the explicitly defined task profiles and why. More than one selected pipeline is expected when output requirements or resource constraints differ. Multiple profiles are useful only when each has a distinct requirement contract and benchmark-supported selection; duplicating configurations without a task distinction does not strengthen the result.

The final contribution is therefore not required to be a novel neural architecture. It consists of the independently designed NucleoBench system, the controlled comparison method, and the reproducible task-specific pipeline and release profiles derived from its evidence. Compatible component modifications or ablations remain valuable when they answer a concrete profile requirement, but novelty must not be manufactured by combining model-native components that do not form a valid method.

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

The release layer should bind a validated run to a task profile. At minimum it should preserve:

- task and required output contract;
- model identity and checkpoint;
- preprocessing and input constraints;
- decoder, postprocessing, and thresholds;
- selected tiling strategy, input/output geometry, padding, and resource-relevant inference settings;
- supporting benchmark results and provenance;
- known limitations and unsupported uses.

## Next Decisions

1. Create a dataset inventory table for CoNSeP, CPM17, PanNuke, MoNuSeg, MoNuSAC, Lizard, and NuInsSeg.
2. Reevaluate representative old runs so their summaries contain the current instance metrics.
3. Implement and validate any additional postprocessing search under the eval-only policy; keep test frozen and report the search budget.
4. Add derived detection precision, recall, and F1 if they are useful for interpretation.
5. Keep U-Net and DistanceMap U-Net as the first controlled comparison pair.
6. Validate the reference-aligned CellViT-256 binary-HV integration against an official checkpoint or matched training run; extend the dataset contract separately before claiming typed PanNuke parity.
7. Close the documented StarDist, HoVer-Net, Cellpose v3 and CellViT reproduction gaps now that all six model families have common PyTorch integrations.
8. Extend the existing `RawPredictionArtifact`, `DecodedPredictionArtifact` and `SegmentationArtifact` contracts: the final artifact currently has an optional instance mask and metadata, but no dedicated class-map field or separately named native/instance-derived semantic views.
9. Extend resource summaries if runtime, RAM, and GPU measurements are stable enough for thesis-level comparison.
10. Define the initial task-profile requirement contracts and the evidence required to select a pipeline for each profile.
11. Distinguish native semantic output from instance-derived semantic output in artifacts, metrics, and release metadata.
12. Extend release export so a release records its intended task, output contract, supporting benchmark evidence, and limitations.
13. When a newly integrated model introduces a reusable inference operation, add it to the relevant component registry instead of retaining a model-name branch; `center_valid` tiling is the first concrete example.
