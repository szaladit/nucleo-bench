# Datasets

The raw dataset parsers expose one common interface: RGB image, binary semantic mask, integer instance mask, stable sample/group identifiers, optional stratum, and source-file metadata. Every currently supported raw dataset has instance annotations.

Raw files are stored under `datasets/raw_datasets/`, which is excluded from Git. Keep each downloaded dataset in its original layout under `datasets/raw_datasets/<dataset>/`. The pipeline resolves this location through `DATASET_ROOT` in `config/sys_config.py`.

## Downloads

Download and extract each dataset into the indicated directory. Kaggle downloads may require a Kaggle account and acceptance of the dataset's terms.

| Dataset | Download | Target directory |
| --- | --- | --- |
| ConSep | [Kaggle](https://www.kaggle.com/datasets/karthikperupogu/consep) | `datasets/raw_datasets/ConSep/` |
| CPM17 | [Kaggle: Histopathological Image Segmentation Datasets](https://www.kaggle.com/datasets/ayush02102001/tnbc-seg) | `datasets/raw_datasets/cpm17/` |
| PanNuke | [Fold 1](https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_1.zip), [Fold 2](https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_2.zip), [Fold 3](https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_3.zip) | `datasets/raw_datasets/PanNuke/` |
| MoNuSeg | [Kaggle](https://www.kaggle.com/datasets/tuanledinh/monuseg2018) | `datasets/raw_datasets/MoNuSeg/` |
| MoNuSAC | [Training data](https://drive.google.com/file/d/1lxMZaAPSpEHLSxGA9KKMt_r-4S8dwLhq/view), [test data](https://drive.google.com/file/d/1G54vsOdxWY1hG7dzmkeK3r0xz9s-heyQ/view) | `datasets/raw_datasets/MoNuSAC/` |
| Lizard | [Kaggle](https://www.kaggle.com/datasets/aadimator/lizard-dataset) | `datasets/raw_datasets/Lizard/` |
| NuInsSeg | [Kaggle](https://www.kaggle.com/datasets/ipateam/nuinsseg) | `datasets/raw_datasets/NuInsSeg/` |

Parser implementations are grouped under `datasets/dataset_parsers/`; `dataset_loader.py` imports their public classes from that package. Shared dataset views live in `dataset_wrappers.py`, while `dataset_splitter.py` owns train/eval/test assignment.

## Split strategies

`CONFIG["split_strategy"]` selects one of two policies:

- `official`: preserves native roles wherever they exist. PanNuke uses fold1/fold2/fold3 as train/eval/test. ConSep and CPM17 keep their native test set intact and deterministically divide only the native training set into train and eval. Datasets without native splits receive a deterministic group-aware 70/15/15 fallback.
- `generated`: combines all native roles within each source dataset, then creates a deterministic, group-aware and, where metadata is available, stratified 70/15/15 train/eval/test split.

The generated split seed and ratios are system defaults in `config/sys_config.py`. Group IDs are assigned before splitting, so related samples cannot cross role boundaries. `all_dataset` is assembled dynamically from the selected role of each source dataset; the old materialized `AllDatasets` directory is no longer read. A locally preserved legacy copy may exist under `datasets/raw_datasets/AllDatasets`, but the pipeline ignores it.

Preprocessed artifacts always use these role names:

```text
generated_files/preprocessed_dataset/<dataset>/train/
generated_files/preprocessed_dataset/<dataset>/eval/
generated_files/preprocessed_dataset/<dataset>/test/
```

The manifest fingerprints both the split policy and the selected sample IDs, preventing an `official` cache from being mistaken for a `generated` cache.

## Supported datasets

### ConSep

Reads `ConSep/Train` and `ConSep/Test`. MAT `inst_map` labels provide semantic and instance targets. Under `official`, the native Test folder remains test-only.

### CPM17

Reads `cpm17/train` and `cpm17/test`. MAT `inst_map` labels provide semantic and instance targets. Under `official`, the native test folder remains test-only.

### PanNuke

Reads the official NPY release layout:

```text
PanNuke/Training/.../fold1/
PanNuke/Validation/.../fold2/
PanNuke/Testing/.../fold3/
```

The first five mask channels contain class-specific instance IDs; the sixth is background. The parser creates one globally unique instance-ID map per image and also exposes a nucleus-type map. PanNuke therefore supports semantic and instance-segmentation training and evaluation.

### MoNuSeg

Reads H&E images and XML nucleus polygons. Polygons are rasterized as integer instances. As no native role folders are used by this project, both strategies create deterministic 70/15/15 roles.

### MoNuSAC

Recursively pairs images and XML annotations. Case-directory IDs are used as split groups, keeping images from the same case together.

### Lizard

Pairs PNG images from `lizard_images1`/`lizard_images2` with MAT labels under `lizard_labels/Labels`. `inst_map` provides instance targets.

### NuInsSeg

Pairs tissue images with integer label masks. Tissue names are used as strata during generated splitting to improve tissue-distribution balance.
