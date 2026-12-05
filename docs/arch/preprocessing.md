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
    source[Original native dataset files] --> copy[Copy full images and annotations]
    copy --> processing[Apply enabled image filters once]
    processing --> split[Existing dataset loader and split policy]
    split --> raw[Load copied image and mask]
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

- `source_copy.py`: prepares every selected native dataset before splitting, copying annotations verbatim and applying enabled filters once to complete RGB images. With filtering disabled, images are also copied verbatim.
- `datasets/dataset_loader.py`: uses the same native parsers and split rules with the copied source root.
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

## Classical Image Enhancement

The shared `pipeline/image_processing/` package owns the algorithms, numeric
helpers, diagnostic writers and settings. The preprocessing stage owns dataset
orchestration and calls the shared RGB implementation.

The algorithms live in `pipeline/image_processing/rgb.py` as separate
named functions. `apply_image_processing()` applies the configured ordered chain;
`source_copy.py` materializes its results in a native dataset copy before the
ordinary loader creates the split. `ImageProcessedDataset` remains an optional
programmatic compatibility adapter, outside the run workflow. The image transforms and
diagnostic definitions are ported from the author's earlier C# coursework,
`../ImageProcessing/ImageProcessing/ImageProcessor.cs` (relative to this repository).

The chain can contain the following algorithms. Historical single-filter
configurations still use `preprocessing_filter` (`none` is the default):

| Config value | Function | Definition / parameters |
| --- | --- | --- |
| `clahe` | `clahe()` | Lab luminance only; `clahe_clip_limit`, `clahe_grid_size` |
| `median` | `median_filter()` | Per-channel median; odd `median_kernel_size` |
| `negate` | `negate()` | `255 - value` per RGB channel |
| `gamma` | `gamma()` | `255*(value/255)^gamma`; positive `gamma` |
| `logarithmic` | `logarithmic()` | `logarithmic_coefficient*log(1+value)`, default coefficient `255/log(256)` |
| `grayscale` | `grayscale()` | Integer `(30*R+59*G+11*B)/100`, repeated in three channels |
| `equalize` | `histogram_equalization()` | Global grayscale CDF equalization, repeated in three channels |
| `average` | `averaging_filter()` | Uniform square kernel; `filter_radius` from 1 to 10 |
| `gaussian` | `gaussian_filter()` | Normalized Gaussian; `filter_radius`, positive `gaussian_sigma` |
| `sobel` | `sobel()` | 3x3 gradient magnitude, clipped to 255, repeated in three channels |
| `laplacian` | `laplacian()` | Absolute four-neighbour Laplacian, repeated in three channels |
| `erosion`, `dilation`, `opening`, `closing` | Same-named functions | RGB channel-wise intensity morphology; odd `morphology_kernel_size` |

Convolution and derivative filters replicate border pixels, matching the C#
implementation. RGB intensity morphology uses elliptical kernels and zero outside
the image. Grayscale/edge transforms preserve HWC shape and three channels but
discard colour information; their segmentation utility must be measured.

CLAHE equalizes only the Lab luminance channel, with `clahe_clip_limit` (positive,
default 2.0) and `clahe_grid_size` (grid cells per dimension, default 8).
Median filtering uses `median_kernel_size` (odd width in pixels, at least 3).
The RGB uint8 image is filtered before dataset splitting, tiling, spatial augmentation, and model
normalization. Masks, instance labels, type labels, and sample IDs are preserved.
The same function filters complete input images before standalone prediction
and exported Python-release inference. Dataset evaluation reads the already
filtered cached images and does not apply the filter a second time.

Changing input filtering requires a separate training run for a controlled
comparison. Keep the image split, initialization seed, and training budget fixed.
The active filter and its effective parameters enter the preprocessing
fingerprint. Loading a cache built with a different filter is rejected even when
preprocessing is disabled. Old saved runs without these settings retain `none`,
independently of the current user configuration. ONNX exports describe the filter
in their metadata; image filtering remains outside the model graph and must be
applied before tiling by the consuming application.

### GUI Workflow And Disposable Dataset

In **Train & Eval > Preprocessing**, **Image Preprocessing** appears above
Dataset split. **Enable** controls whether the saved chain affects the run.
**Open** opens a modal editor with up to four arbitrary sample images in
four columns. These paths are used only for preview and never enter run configs.
All samples receive the same chain, at their full resolution, on a worker thread.
The window offers an original-image toggle and zoom for inspection.
Filter and parameter sliders stay 320 pixels wide. The four preview areas grow
with the window; the filter list remains scrollable below them.

Each algorithm has an Amount slider from 0 to 100 percent and, where applicable,
expandable parameters in their native units. Zero skips the step; 100 applies
the exact algorithm; intermediate values blend its result with the input to
that step. The chain runs in the displayed top-to-bottom order. **Apply** saves
the draft into the current configuration tab and closes the editor. **Discard**,
closing the window or Esc abandons edits. **Reset all** sets every amount to zero
and previews the originals; Apply is still required to save that reset.

Every run prepares the same disposable native source tree, with filtering enabled
or disabled:

```text
generated_files/preprocessed_dataset/filtered_dataset/raw_datasets/
    ConSep/...
    MoNuSeg/...
    PanNuke/...
    ...
```

All images in all native partitions of the selected training and evaluation
datasets are copied before any split is assigned, including images beyond the
preview samples. `all_dataset` expands to the supported sources, deduplicating
overlapping selections. With filtering disabled or all amounts zero, image files
are copied byte for byte. With filtering enabled, each full image is filtered
once. Native folder structure and sample stems are retained. PanNuke keeps its
NPY layout and dtype, written one image at a time; JPEG inputs in NuInsSeg become
lossless PNGs with the same stem so the saved pixels match the preview.

Annotations are always copied byte for byte. The ordinary dataset loader receives
only a different source root; its parsers, grouping and official/generated split
rules are unchanged. Tiling, train-only augmentation, empty-mask removal and
standard PNG export then operate as before. They read the prepared source and
never call the image filters again, including during tile-list construction.
The usual derived dataset cache remains at:

```text
generated_files/preprocessed_dataset/<dataset>/<split>/
    images/
    masks/
    instance_masks/
    type_masks/  # when available
```

Only the roles requested by the existing workflow are materialized in this
derived cache. Full source preparation covers every image even for a train-only
run. Original source images and annotations remain untouched; derived masks
receive only the existing matching geometric operations.

Only `filtered_dataset` is disposable; other caches and source datasets are
preserved. A process lock, held until the run finishes or fails, prevents another
run from deleting these copies while they are being used. Links and junctions in
the disposable directory are rejected before cleanup. The next run
rebuilds the directory even if its settings match the previous run.

Existing run artifacts are retained. The additional `image_processing.json`
records schema version, enable state and the ordered active steps with their
amounts and effective parameters. Full editable settings also remain in the
ordinary `config.json`. The run contains no additional dataset copies or preview
image paths. Both enabled and disabled profiles use the same source-copy and
dataset-loading workflow. Historical single-filter settings remain supported.

### Histogram And Feature-Point Analysis

`histogram()` returns 256 grayscale intensity counts. `feature_points()` returns
`(x,y)` coordinates of local central-difference gradient maxima, retaining ties
among four neighbours. This follows the coursework's `FeaturePoints` method; it
is not Harris/SIFT and does not estimate nucleus centres.

Enable `preprocessing_save_histogram` and/or `preprocessing_save_feature_points`
to save numerical `.npz` arrays and separate histogram/marked-image PNGs. The
feature threshold uses the original 0-255 scale (`preprocessing_feature_threshold`,
default 40). `preprocessing_diagnostics_limit` limits original images per split
(default 4; 0 disables output). Run artifacts go under
`<run>/image_processing/preprocessing/<dataset>/<role>/`; preprocessing without a
run directory writes analysis under the split cache's `image_processing/` folder.
Analysis is also available when reusing an unchanged image cache. Diagnostic
settings do not change the cache fingerprint or training images. The histogram
canvas and red feature markers are never used as model inputs or annotations.

## Cache And Manifest Policy

The ordinary preprocessed dataset directory is a reusable cache, not a private copy per run:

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

Before preprocessing, the pipeline compares the desired fingerprint with the stored manifest and validates the current file count. If both match, rebuilding the derived cache is skipped. The disposable native source copy is still recreated for the run. Each run saves `dataset_manifests.json` as a snapshot of the dataset artifacts it used; manifests still validate the effective filter chain before loading. Unfiltered copies preserve source timestamps, permitting reuse of compatible derived caches.

## Related Documents

- [Datasets](datasets.md)
- [Training](training.md)
- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
