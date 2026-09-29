# Preprocessing Architecture

The preprocessing module converts dataset-specific raw samples into a standardized image and mask artifact consumed by both training and evaluation.

## Input And Output

```mermaid
graph LR
    config[Preprocess Config] --> preprocess[Preprocessing]
    raw[Raw Dataset Interface] --> preprocess

    preprocess --> train[Training Dataset Artifact]
    preprocess --> eval[Eval Dataset Artifact]
    preprocess --> test[Test Dataset Artifact]
```

```text
generated_files/preprocessed_dataset/<dataset>/<split>/
    images/
    masks/
    instance_masks/
```

Each image, mask, and optional instance-mask file has the same PNG filename. Preprocessing writes a standardized cache artifact that can be reused when its manifest still matches the requested configuration and source files.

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
    filter --> validate[Validate File Sets]
    validate --> manifest[Update Dataset Manifest]
```

## Component Responsibilities

- `pipeline/tiling.py`: owns reusable coordinate extraction and the registered inference stitching strategies.
- `pipeline/preprocessing/tiling.py`: applies the shared coordinate and extraction utilities to dataset images and masks.
- `augmentation.py`: applies configured deterministic flips and rotations to image and mask together.
- `preprocess_dataset.py`: writes standardized files, removes empty-mask pairs, tracks progress, validates file sets, and counts final samples.
- `utils/dataset_manifest.py`: fingerprints preprocessing settings and source-file metadata so compatible cached splits can be reused.

Dataset tiling and augmentation belong to preprocessing. Training does not create additional samples. Whole-image evaluation and release prediction may use the same tiling registry to reconstruct an output map without changing the cached dataset.
During sequential preprocessing, tiling caches the current raw image and mask so multiple patches do not repeatedly parse the same source files.

## Split Rules

- The dataset selected for training may receive tiling and configured offline augmentation variants.
- Eval and test data may receive tiling but use only the original orientation.
- Without tiling, the full raw image and binary mask pass through the same standardization boundary.
- `official` preserves PanNuke fold1/fold2/fold3 as train/eval/test. For ConSep and CPM17 it preserves the native test folder and splits only the native training folder into train and eval.
- `generated` recombines a source dataset's native roles and creates deterministic, group-aware 70/15/15 train/eval/test roles.
- Datasets without native role folders use deterministic, group-aware 70/15/15 splitting in either strategy.
- `all_dataset` is assembled dynamically from the corresponding role of every supported source dataset.

## Cache And Manifest Policy

The preprocessed dataset directory is a reusable cache, not a private copy per run:

```text
generated_files/preprocessed_dataset/<dataset>/dataset_manifest.json
```

Each manifest split stores a fingerprint hash based on:

- dataset name and split;
- role (`train`, `eval`, or `test`);
- split strategy, ratios, and seed;
- selected sample count and stable sample-ID hash;
- tiling strategy, input/output geometry, stride, and padding settings;
- offline variants;
- source file count;
- source file path, size, and modification-time metadata.

Before preprocessing, the pipeline compares the desired fingerprint with the stored manifest and validates the current file count. If both match, preprocessing is skipped. Each run still saves `dataset_manifests.json` as a snapshot of the dataset artifacts it used.

## Related Documents

- [Datasets](datasets.md)
- [Training](training.md)
- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
