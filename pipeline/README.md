# Pipeline

This directory contains the main processing stages of NucleoBench.

## Stages

- `preprocessing/`: converts raw datasets into the standardized cached dataset format.
- `training/`: trains a configured segmentation model and writes training artifacts.
- `inference/`: runs model forward passes and emits model-native raw prediction artifacts.
- `decoding/`: automatically converts each model's native outputs to the common prediction representation.
- `postprocessing/`: converts model probability maps into semantic and instance masks.
- `tuning/`: selects decoder and postprocessing parameters on validation data.
- `evaluation/`: computes semantic and instance metrics and writes evaluation artifacts.
- `export/`: writes prediction masks, maps, overlays, previews, and metadata.

The supporting project modules stay outside this directory:

- `models/`: neural network architectures and model factory.
- `datasets/`: raw and preprocessed dataset parsers.
- `config/`: user-facing and system-level configuration.
- `tools/`: manually runnable commands.
- `utils/`: shared low-level helpers.

The `pipeline/` packages are reusable processing components. Application workflows live in `usecases/`: `train_eval`, `test`, and `predict`. CLI tools and the GUI call these use cases instead of duplicating pipeline logic.

Each stage package uses `main.py` for its public programmatic entry point. These
modules compose the smaller algorithms in their package; they are not separate
command-line applications. User-facing workflow entry points remain under
`usecases/`.

## Component contracts

Shared stage results are declared in `contracts.py`:

- `RawPredictionArtifact`: model-native logits without ground truth.
- `DecodedPredictionArtifact`: common probability representation with optional scalar distance map or StarDist radial distances.
- `SegmentationArtifact`: semantic and optional instance masks.
- `PredictionRecord`: compatibility record pairing a decoded output with evaluation targets.
- `TrainingResult`: checkpoint path, epoch losses, and aggregate loss values.
- `EvaluationResult`: metrics, the selected or fixed threshold, and threshold-search rows.

`PipelineRunner` remains a compatibility stage façade. Application-level orchestration is owned by `usecases/train_eval.py`, `usecases/test.py`, and `usecases/predict.py`; `main.py`, the queue, and the GUI enter through those use cases.

Evaluation is composed from separate services:

```text
inference -> decoding -> tuning -> postprocessing -> metric scoring
```

Eval selects the semantic threshold, while test calls the same service with that threshold fixed. The instance postprocessor is an explicit run configuration (`postprocessing`) resolved through the shared postprocessor registry. Eval, test, and standalone prediction all use that same registry. Older run configs without the field retain their historical model-based default.
