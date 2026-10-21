# Training Architecture

The training module consumes standardized samples, verifies that the configured batch fits GPU memory, optimizes the model, and produces reusable run artifacts.

## Training Flow

```mermaid
graph TB
    dataset[Preprocessed Train Dataset] --> loader[DataLoader]
    adapter[Model Input Adapter] --> loader

    loader --> preflight[CUDA Memory Preflight]
    model_factory[Model Factory] --> preflight

    preflight -->|pass| trainer[Training Loop]
    preflight -->|OOM| error[Actionable Error Before Training]

    trainer --> loss[BCE and Dice Loss]
    trainer --> distance_loss[Optional Distance-map Loss]
    loss --> backward[Backward Pass]
    distance_loss --> backward
    backward --> optimizer[Adam Step]
    optimizer --> metrics[Training Metrics]
    optimizer --> checkpoint[Checkpoint]
```

## Components

### DataLoader

`create_data_loader()` batches samples and uses the shared model input adapter. Images become normalized channel-first float tensors, while masks become single-channel float tensors. Training batches are shuffled.

When the configured model needs instance targets, the loader wraps the dataset so each sample also contains an instance mask. `distancemap_unet` uses it to build normalized per-instance distance maps, while `stardist` derives normalized object-probability and radial-boundary targets.

HoVer-Net derives NP/HV supervision, Cellpose derives probability/flow targets, and CellViT uses binary/HV targets with optional nuclei-type supervision when compatible labels and enabled type-loss weights are present. A structurally present head is not necessarily supervised; tissue-label training is not provided by the current CellViT dataset route.

### CUDA Preflight

`preflight.py` runs one complete forward, loss, backward, and optimizer step on a temporary model. The real model and checkpoint remain untouched. If CUDA memory is insufficient, training stops before progress can be lost and suggests reducing batch size or enabling tiling.

### Trainer

`train_one_epoch()` owns the repeated optimization steps, progress output, resource monitoring, and per-step loss collection. It does not load raw data or perform augmentation.

For plain U-Net outputs, the loss is BCE plus Dice loss on the semantic nucleus mask. For `DistanceMapUNet` dictionary outputs, the trainer adds an auxiliary MSE loss between the predicted distance branch and distance targets derived from instance masks.

For `StarDist2D`, BCE supervises the normalized object-probability target and a foreground-masked MAE supervises the radial distances, with a small background regularization term.

HoVer-Net combines NP cross-entropy/Dice with HV MSE/MSGE. Cellpose combines probability BCE and flow regression. CellViT uses binary CE/Dice, HV MSE/MSGE and optionally type losses. The model definitions and presets identify these bundles; they are not interchangeable semantic losses.

## Outputs

```mermaid
graph LR
    train[Training] --> checkpoint[checkpoint.pth]
    train --> metrics[train_metrics.csv]
    train --> resources[train_resource_usage.csv]
```

The checkpoint contains model state, optimizer state, and the completed epoch number. These artifacts belong to the current timestamped run.

`TrainingService` currently saves the checkpoint after the configured epoch loop. It does not select the best epoch on validation data. The split seed must be distinguished from training initialization/data-order seeds; a deterministic split alone is not a deterministic training claim.

## Boundary

Training accepts:

- a preprocessed dataset;
- a model;
- optimizer and batch settings;
- run output paths.

Training returns model progress and artifacts. It does not know how raw datasets are parsed or how evaluation metrics are selected.

## Related Documents

- [Preprocessing](preprocessing.md)
- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
