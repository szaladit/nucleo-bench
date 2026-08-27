# Datasets

This folder contains the raw datasets supported by NucleoBench. The parsers convert each dataset into the same internal interface: RGB image, binary nucleus mask, and, when available, integer-labeled instance mask.

## AllDatasets

AllDatasets is a generated mixed dataset stored under `AllDatasets/train` and `AllDatasets/eval`. It combines the currently available supported datasets into one larger training/evaluation source, while keeping a deterministic 80/20 split inside each original source group. This means, for example, that ConSep Train, ConSep Test, CPM17 train, CPM17 test, PanNuke train, PanNuke validate, and each unsplit dataset source are split independently before being merged. It is useful for training a more general release-oriented model, but it should be interpreted differently from a clean single-benchmark experiment because samples from official benchmark test folders may be redistributed into the mixed train/eval pool.

## ConSep

ConSep contains colorectal histology image patches with `.mat` label files. In this project it is read from `ConSep/Train` and `ConSep/Test`, so it has an explicit train/eval-style split. Its labels contain an `inst_map`, which makes it useful for both semantic segmentation and instance-level metrics such as AJI and PQ. It is a good benchmark for crowded nuclei, touching objects, and glandular tissue regions where simple binary segmentation can look acceptable but instance separation still fails.

## CPM17

CPM17 is organized similarly to ConSep in this repository, with `train` and `test` folders containing images and `.mat` labels. The parser uses the `inst_map` field to derive both binary masks and instance masks. It is useful as a smaller controlled benchmark for checking whether a pipeline works beyond one dataset layout. Because it has instance annotations, it fits the U-Net versus DistanceMapUNet comparison especially well.

## MoNuSeg

MoNuSeg contains H&E tissue images and XML polygon annotations for nuclei. In this project it is treated as an unsplit dataset, so when it is used as both train and eval source the pipeline creates a deterministic 80/20 split. The parser rasterizes XML regions into an integer instance mask, then derives the binary mask from it. It is a classic nuclei segmentation dataset, useful for comparing against older literature and for sanity-checking whether newer pipelines still handle standard benchmark data.

## MoNuSAC

MoNuSAC contains tissue images grouped in case-like folders, with XML annotations next to the images. The parser scans the full directory tree and pairs each image with its matching XML file. It provides instance-level annotations and has more varied tissue/case structure than MoNuSeg, which makes it useful for robustness checks. It is a good candidate when the question is not only "does the model fit one dataset?", but "does the preprocessing and postprocessing stay stable across heterogeneous samples?"

## PanNuke

PanNuke is stored here with split folders such as `train` and `validate`, each containing `images` and `masks`. The current parser loads the masks as binary foreground masks, so it is currently used mainly for semantic segmentation experiments inside NucleoBench. The dataset is interesting because PanNuke is widely used in modern nuclei segmentation/classification papers and connects well to CellViT-style literature. Later, it may be worth extending the parser to preserve instance and type information if the local mask format supports it.

## Lizard

Lizard contains colon histology images split across `lizard_images1` and `lizard_images2`, with `.mat` labels under `lizard_labels/Labels`. The labels include instance maps and additional nucleus metadata such as class, bounding box, and centroid, although the current parser uses the instance map for segmentation. It is large compared with the earlier datasets, so it is useful for stress-testing preprocessing speed, manifest reuse, and training runtime. For the thesis it is especially useful when discussing scalability and why progress bars, dataset caching, and reproducible splits matter.

## NuInsSeg

NuInsSeg is organized by tissue type, for example separate folders for different human and mouse tissues. The parser scans each tissue folder and pairs files from `tissue images` with matching files from `label masks`. Its label masks are loaded as integer instance masks, so it supports both semantic and instance-level evaluation. It is valuable for cross-tissue robustness experiments because it covers a broader set of tissue appearances than the narrower colon-focused datasets.

## Current Split Policy

Some datasets have an explicit folder-level split, such as ConSep, CPM17, PanNuke, and the generated AllDatasets folder. Others are treated as unsplit by the current pipeline, including MoNuSeg, MoNuSAC, Lizard, and NuInsSeg. For unsplit datasets, when the same dataset is selected for training and evaluation, NucleoBench creates a deterministic 80/20 train/eval split using the system seed in `config/sys_config.py`. AllDatasets already contains a materialized 80/20 split and is therefore loaded directly from its `train` and `eval` folders.
