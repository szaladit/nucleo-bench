# CellViT Notes

This note maps the official CellViT repository to the NucleoBench framework. CellViT is one of the six mandatory model-family integrations. The upstream code is used as a read-only architectural and configuration reference; complete native-pipeline reproduction remains deferred work.

## Repository Role

Local reference checkout:

- path: `external/model_repositories/cellvit`;
- origin: `https://github.com/TIO-IKIM/CellViT.git`;
- branch at the time of this note: `main`;
- pinned commit for the current analysis: `05097e18e3d194a65121042f631b5753069f5ee3`.

Verify and update the pinned commit before producing the final benchmark preset or thesis results.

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

CellViT training expects richer labels than the current semantic-mask pipeline.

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

This differs from the thesis framework, where training currently assumes:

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

The current thesis evaluator assumes:

```text
model(images)
  -> sigmoid
  -> threshold search
  -> semantic metrics
```

Therefore, CellViT cannot be compared fairly to the current U-Net only with the existing evaluator if the thesis question is instance segmentation.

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

### Phase 2: Native NucleoBench Integration

Implement CellViT as a native PyTorch model family while preserving its model-defining dependencies:

- model output contract can return dict outputs.
- datasets can expose instance maps and HV maps.
- training loss can be branch-specific.
- postprocessing can produce instance maps.
- evaluator can compute PQ/AJI/detection F1.

This is a real framework extension, not a small model swap.

### Phase 3: Verification And Benchmarking

- add unit, integration, and smoke tests;
- create a versioned `reference_aligned` benchmark preset;
- verify output shapes, losses, decoding, training, evaluation, test, and prediction;
- benchmark CellViT under the same dataset, metric, artifact, and resource-reporting contract as the other model families;
- document every deviation from the pinned upstream configuration.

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

- Which CellViT checkpoint is most realistic on 8 GB VRAM?
- Can MoNuSeg inference run locally with 256 patches and batch size 1?
- Which CellViT classification outputs can be compared fairly across the selected datasets?
- Which upstream settings must be adapted for the shared `256 x 256` benchmark protocol?
