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
    loss --> backward[Backward Pass]
    backward --> optimizer[Adam Step]
    optimizer --> metrics[Training Metrics]
    optimizer --> checkpoint[Checkpoint]
```

## Components

### DataLoader

`create_data_loader()` batches samples and uses the shared model input adapter. Images become normalized channel-first float tensors, while masks become single-channel float tensors. Training batches are shuffled.

### CUDA Preflight

`preflight.py` runs one complete forward, loss, backward, and optimizer step on a temporary model. The real model and checkpoint remain untouched. If CUDA memory is insufficient, training stops before progress can be lost and suggests reducing batch size or enabling tiling.

### Trainer

`train_one_epoch()` owns the repeated optimization steps, progress output, resource monitoring, and per-step loss collection. It does not load raw data or perform augmentation.

## Outputs

```mermaid
graph LR
    train[Training] --> checkpoint[checkpoint.pth]
    train --> metrics[train_metrics.csv]
    train --> resources[train_resource_usage.csv]
```

The checkpoint contains model state, optimizer state, and the completed epoch number. These artifacts belong to the current timestamped run.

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
