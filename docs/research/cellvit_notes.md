# CellViT Notes

This note maps the official CellViT repository to the NucleoBench framework. CellViT is one of the six mandatory model-family integrations. The upstream code is used as a read-only architectural and configuration reference; complete native-pipeline reproduction remains deferred work.

## Repository Role

Local reference checkout:

- path: `external/model_repositories/cellvit`;
- origin: `https://github.com/TIO-IKIM/CellViT.git`;
- branch at the time of this note: `main`;
- pinned commit for the current analysis: `05097e18e3d194a65121042f631b5753069f5ee3`.

The checkout and pin were verified before creating the first benchmark preset. The selected architectural reference is `CellViTHV/ViT256/Best-Setting` with shared skip connections.

## Implemented NucleoBench Profile

The first native profile is `CellViT-256 binary HV`, with fidelity label `reference_aligned`. It includes:

- the official ViT-256 encoder dimensions: patch size 16, embedding dimension 384, depth 12, six attention heads and skip layers 3, 6, 9 and 12;
- the official shared CellViT decoder topology;
- binary nuclei, horizontal/vertical, nuclei-type and tissue output heads;
- binary cross-entropy/Dice and HV MSE/MSGE training losses;
- HV-guided instance reconstruction;
- AdamW hyperparameters and the 25-epoch encoder-freeze option from the selected paper configuration;
- raw and tiled propagation of binary, HV and nuclei-type outputs;
- GUI configuration, artifact export and a versioned benchmark preset.

The reference architecture has 297 state-dictionary entries and 33,151,895 parameters for the two-class/one-tissue NucleoBench profile. Its keys and tensor shapes match an official `CellViT256Shared` instantiated with the same head sizes. After strict state-dictionary transfer, the tissue, binary, HV and type outputs matched exactly in the tested CPU forward pass.

The full PanNuke configuration uses six nuclei classes and nineteen tissue classes. NucleoBench defaults to two nuclei classes and one placeholder tissue class in the cross-dataset preset. PanNuke nuclei-type masks are now preserved through tiling and preprocessing and can enable the type CE/Dice losses in a dedicated six-class run. Tissue labels are not yet carried through the preprocessed training batches, so the tissue head remains structurally present but untrained in the current native route.

CellViT is not only a model definition. It is a full experiment framework with:

- YAML-driven experiment configuration.
- dataset preparation scripts for PanNuke and MoNuSeg.
- training entrypoints for CellViT, StarDist, and CPP-Net variants.
- inference scripts for PanNuke, MoNuSeg, and WSI-style cell detection.
- paper logs and configs under `logs_paper/`.

Important external files:

- `external/model_repositories/cellvit/cell_segmentation/run_cellvit.py`
- `external/model_repositories/cellvit/models/segmentation/cell_segmentation/cellvit.py`
- `external/model_repositories/cellvit/cell_segmentation/experiments/experiment_cellvit_pannuke.py`
- `external/model_repositories/cellvit/cell_segmentation/trainer/trainer_cellvit.py`
- `external/model_repositories/cellvit/cell_segmentation/inference/inference_cellvit_experiment_monuseg.py`
- `external/model_repositories/cellvit/cell_segmentation/datasets/pannuke.py`
- `external/model_repositories/cellvit/cell_segmentation/datasets/monuseg.py`
- `external/model_repositories/cellvit/cell_segmentation/utils/post_proc_cellvit.py`
- `external/model_repositories/cellvit/cell_segmentation/utils/metrics.py`

## High-Level Pipeline

CellViT uses a ViT/SAM encoder inside a U-Net-like segmentation architecture:

```text
image
  -> ViT / SAM encoder
  -> extracted transformer layers as skip features
  -> branch-specific upsampling decoders
  -> nuclei binary map
  -> HV map
  -> nuclei type map
  -> watershed/morphology postprocessing
  -> instance map and instance metadata
```

This is closer to HoVer-Net-style instance segmentation than to a plain semantic U-Net.

## Model Outputs

The base `CellViT` forward pass returns a dictionary, not a single tensor:

- `tissue_types`: tissue-level classification logits.
- `nuclei_binary_map`: 2-channel binary nuclei logits.
- `hv_map`: 2-channel horizontal/vertical regression map.
- `nuclei_type_map`: multiclass nuclei type logits.
- optionally `regression_map`.

The model then derives instance predictions through `calculate_instance_map()`, which combines:

- argmax of `nuclei_type_map`,
- argmax of `nuclei_binary_map`,
- raw `hv_map`,
- `DetectionCellPostProcessor`.

## Dataset Contract

CellViT training expects richer labels than a purely semantic-mask pipeline. NucleoBench now preserves instance IDs and optional nuclei-type masks through preprocessing; sample-level tissue labels are not yet part of the shared contract.

PanNuke samples return:

- image tensor `(3, H, W)`.
- `instance_map`: each nucleus has its own integer ID.
- `nuclei_type_map`: pixel map of nuclei classes.
- `nuclei_binary_map`: binary nuclei/background map.
- `hv_map`: horizontal/vertical map generated from the instance map.
- tissue type string.
- image name.

MoNuSeg samples return:

- image tensor.
- `instance_map`.
- `nuclei_binary_map`.
- `hv_map`.
- image name.

Important consequence: a binary mask alone is not enough to train CellViT natively. We need instance IDs, and for PanNuke-like classification also nuclei type labels and tissue labels.

## Loss And Training

CellViT uses branch-specific loss dictionaries. Defaults include:

- `nuclei_binary_map`: cross entropy + Dice.
- `hv_map`: MSE + MSGE.
- `nuclei_type_map`: cross entropy + Dice.
- `tissue_types`: cross entropy.

The trainer unpacks predictions and masks into a `DataclassHVStorage` object, computes losses per branch, and logs binary Dice/Jaccard, tissue accuracy, bPQ, and mPQ.

The original thesis baseline assumed:

```text
model(images) -> single binary mask logit
loss = BCEWithLogitsLoss + DiceLoss
```

## Evaluation And Metrics

CellViT evaluates both semantic and instance behavior:

- binary Dice,
- binary Jaccard/IoU,
- detection F1,
- precision,
- recall,
- DQ,
- SQ,
- PQ,
- bPQ,
- mPQ.

The instance metrics require contiguous instance IDs and postprocessed instance maps, not just thresholded probability masks.

The original semantic-only evaluator assumed:

```text
model(images)
  -> sigmoid
  -> threshold search
  -> semantic metrics
```

The shared evaluator now accepts reconstructed instance maps and computes the common semantic and instance metrics. CellViT can therefore be compared under the same benchmark contract, while type-aware and tissue-aware metrics remain a separate extension.

## Preprocessing And Data Layout

CellViT uses its own prepared dataset layout.

PanNuke is converted from fold-level `.npy` arrays into per-image folders:

```text
fold0/
  images/*.png
  labels/*.npy
  types.csv
  cell_count.csv
dataset_config.yaml
weight_config.yaml
```

MoNuSeg is resized to `1024 x 1024`, converts XML annotations into `.npy` instance masks, and stores:

```text
training/images/*.png
training/labels/*.npy
testing/images/*.png
testing/labels/*.npy
```

## Integration Strategy

### Phase 1: Upstream Analysis And Configuration Extraction

Use the pinned repository checkout to identify the architecture, target generation, branch-specific losses, postprocessing, official experiment configurations, checkpoints, and metric definitions. Record which settings can be transferred exactly and which require adaptation to the shared framework.

### Phase 2: Native NucleoBench Integration — implemented

The implemented binary-HV profile preserves the model-defining dependencies needed for common instance segmentation:

- model output contract can return dict outputs.
- datasets expose instance maps from which HV maps are generated.
- training loss can be branch-specific.
- postprocessing can produce instance maps.
- the shared evaluator can compute semantic and instance metrics from the reconstructed instance map.

This is a real framework extension, not a small model swap.

### Phase 3: Reproduction Validation And Benchmarking — next

- validate the corrected official checkpoint against the implemented architecture;
- run a short end-to-end GPU smoke training and inference experiment;
- benchmark CellViT under the same dataset, metric, artifact, and resource-reporting contract as the other model families;
- document every deviation from the pinned upstream configuration.

## Current Fidelity Gaps

The integration must not yet be described as a native CellViT reproduction. Remaining gaps are:

1. Download and validate the corrected official CellViT-256 checkpoint end to end.
2. Validate the newly preserved PanNuke nuclei-type masks and add sample-level tissue labels before enabling the complete published type and tissue loss bundle.
3. Add the official `(0.5, 0.5, 0.5)` image normalization as a selectable preprocessing component.
4. Reproduce the complete augmentation and cell/tissue weighted-sampling policy.
5. Add the exponential learning-rate scheduler and confirm the frozen-encoder transition against the official trainer.
6. Compare the NucleoBench HV reconstruction numerically with the upstream scikit-image implementation.
7. Validate full-image tiling, overlap handling and 20x/40x postprocessing settings on representative datasets.
8. Measure the full-width model on the available 8 GB GPU and reduce batch size or use mixed precision without silently changing the reference architecture.

Running the complete CellViT release pipeline in its own environment and building an external runner adapter are not part of the mandatory implementation. They remain possible future work for native-pipeline and framework-sensitivity studies.

## Hardware Notes

This machine has an RTX 5060 Laptop GPU with about 8 GB VRAM. CellViT's published hardware recommendations are much larger. Practical local settings should start with:

- pretrained inference only.
- batch size `1`.
- small patch size, preferably `256`.
- mixed precision if stable.
- avoid SAM-H and large 1024-patch inference at first.

## Research Takeaways

CellViT is useful for the thesis because it teaches these design ideas:

- ViT/SAM encoders can be used as segmentation backbones.
- transformer layers can act as skip features for a U-Net-like decoder.
- semantic binary masks are not enough for touching nuclei.
- HV maps give geometry for instance separation.
- postprocessing is part of the model pipeline, not a cosmetic afterthought.
- fair comparison needs task-aware metrics: Dice/IoU for semantic segmentation and PQ/AJI/F1 for instance segmentation.

## Open Questions

- Is the corrected CellViT-256 checkpoint practical on 8 GB VRAM with batch size one and mixed precision?
- Can MoNuSeg inference run locally with 256 patches and batch size 1?
- Which datasets provide compatible nuclei-type labels, and which experiments must remain binary-only?
- Which upstream settings must be adapted for the shared `256 x 256` benchmark protocol?
