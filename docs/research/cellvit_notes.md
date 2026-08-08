# CellViT Notes

This note maps the external CellViT repository to this thesis framework. The goal is first to understand and run CellViT as released, then decide which ideas can be integrated cleanly.

## Repository Role

CellViT is not only a model definition. It is a full experiment framework with:

- YAML-driven experiment configuration.
- dataset preparation scripts for PanNuke and MoNuSeg.
- training entrypoints for CellViT, StarDist, and CPP-Net variants.
- inference scripts for PanNuke, MoNuSeg, and WSI-style cell detection.
- paper logs and configs under `logs_paper/`.

Important external files:

- `C:/Repos/CellViT/cell_segmentation/run_cellvit.py`
- `C:/Repos/CellViT/models/segmentation/cell_segmentation/cellvit.py`
- `C:/Repos/CellViT/cell_segmentation/experiments/experiment_cellvit_pannuke.py`
- `C:/Repos/CellViT/cell_segmentation/trainer/trainer_cellvit.py`
- `C:/Repos/CellViT/cell_segmentation/inference/inference_cellvit_experiment_monuseg.py`
- `C:/Repos/CellViT/cell_segmentation/datasets/pannuke.py`
- `C:/Repos/CellViT/cell_segmentation/datasets/monuseg.py`
- `C:/Repos/CellViT/cell_segmentation/utils/post_proc_cellvit.py`
- `C:/Repos/CellViT/cell_segmentation/utils/metrics.py`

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

### Phase 1: Run CellViT As Released

Keep CellViT in its own environment and repository.

Goals:

- install a compatible environment without disturbing this framework.
- download a pretrained checkpoint.
- run inference on a small MoNuSeg setup.
- record exact command, config, checkpoint, output files, metrics, and VRAM behavior.

This phase is about learning the release pipeline, not changing this framework.

### Phase 2: External Runner Adapter

The first integration should be external, not native:

```text
MscThesis config
  -> calls CellViT inference script
  -> CellViT writes outputs
  -> MscThesis imports selected metrics/artifacts
  -> summary.json stores comparable run metadata
```

This avoids copying CellViT's full training framework into the thesis repo too early.

### Phase 3: Native Instance-Segmentation Support

Only after the release pipeline is understood, add native support:

- model output contract can return dict outputs.
- datasets can expose instance maps and HV maps.
- training loss can be branch-specific.
- postprocessing can produce instance maps.
- evaluator can compute PQ/AJI/detection F1.

This is a real framework extension, not a small model swap.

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
- Should the thesis target semantic segmentation only, or explicitly include instance segmentation?
- If instance segmentation is included, should the framework add HoVer-Net/CellViT-style HV labels as a first-class dataset output?
- Should CellViT remain an external baseline, or become a native model family later?
