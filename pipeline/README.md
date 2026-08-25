# Pipeline

This directory contains the main processing stages of NucleoBench.

## Stages

- `preprocessing/`: converts raw datasets into the standardized cached dataset format.
- `training/`: trains a configured segmentation model and writes training artifacts.
- `postprocessing/`: converts model probability maps into semantic and instance masks.
- `evaluation/`: computes semantic and instance metrics and writes evaluation artifacts.

The supporting project modules stay outside this directory:

- `models/`: neural network architectures and model factory.
- `datasets/`: raw and preprocessed dataset parsers.
- `config/`: user-facing and system-level configuration.
- `tools/`: manually runnable commands.
- `utils/`: shared low-level helpers.

The goal of this layout is to make the thesis architecture visible in the codebase: a run is built by connecting dataset loading, preprocessing, training, postprocessing, and evaluation into one reproducible pipeline.
