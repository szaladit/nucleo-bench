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

## Component contracts

Shared stage results are declared in `contracts.py`:

- `PredictionRecord`: normalized model output and the corresponding evaluation targets.
- `TrainingResult`: checkpoint path, epoch losses, and aggregate loss values.
- `EvaluationResult`: metrics, the selected or fixed threshold, and threshold-search rows.

`PipelineRunner` is the orchestration entry point used by `main.py` and the standalone eval/test tools. It enforces stage dependencies while exposing `preprocess`, `train`, and `evaluate` methods that can also be called by a future GUI.

Evaluation is composed from separate services:

```text
inference -> threshold selection -> postprocessing -> metric scoring
```

Eval selects the semantic threshold, while test calls the same service with that threshold fixed. The instance postprocessor is an explicit run configuration (`postprocessing`) resolved through the shared postprocessor registry. Eval, test, and standalone prediction all use that same registry. Older run configs without the field retain their historical model-based default.
