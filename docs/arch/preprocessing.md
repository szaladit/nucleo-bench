# Preprocessing Architecture

The preprocessing module converts dataset-specific raw samples into a standardized image and mask artifact consumed by both training and evaluation.

## Input And Output

```mermaid
graph LR
    config[Preprocess Config] --> preprocess[Preprocessing]
    raw[Raw Dataset Interface] --> preprocess

    preprocess --> train[Training Dataset Artifact]
    preprocess --> test[Evaluation Dataset Artifact]
```

```text
generated_files/preprocessed_dataset/<dataset>/<split>/
    images/
    masks/
```

Each image and mask pair has the same PNG filename. Every preprocess run clears and regenerates the selected split, preventing artifacts from incompatible configurations from being mixed.

## Processing Flow

```mermaid
graph TB
    raw[Load Raw image and mask]
    raw --> tiling{Tiling Enabled}

    tiling -->|yes| tiles[Create Fixed-size Tiles]
    tiling -->|no| full[Keep Full Sample]

    tiles --> variants{Train Augmentation Enabled}
    full --> variants

    variants -->|yes| augment[Generate Fixed Geometric Variants]
    variants -->|no| original[Use Original Variant]

    augment --> save[Save Standard PNG Pair]
    original --> save
    save --> filter[Remove Empty-mask Samples]
```

## Component Responsibilities

- `tiling.py`: calculates tile coordinates, extracts image and mask tiles, and pads boundary tiles when needed.
- `augmentation.py`: applies configured deterministic flips and rotations to image and mask together.
- `preprocess_dataset.py`: writes standardized files, removes empty-mask pairs, tracks progress, and counts final samples.

Tiling and augmentation belong only to preprocessing. Training and evaluation never modify dataset geometry or create additional samples.
During sequential preprocessing, tiling caches the current raw image and mask so multiple patches do not repeatedly parse the same source files.

## Split Rules

- The dataset selected for training may receive tiling and configured offline augmentation variants.
- The dataset selected for evaluation may receive tiling but uses only the original orientation.
- Without tiling, the full raw image and binary mask pass through the same standardization boundary.
- ConSep uses its native Train/Test split; MoNuSeg currently remains one unsplit Full artifact.

## Related Documents

- [Datasets](datasets.md)
- [Training](training.md)
- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
