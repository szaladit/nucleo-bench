# Main Architecture

`main.py` is the pipeline orchestrator. It reads the configuration, selects the requested stages, creates run paths, and connects modules through explicit artifacts.

## Responsibilities

```mermaid
graph TB
    config[config/usr_config.py] --> main[main.py]
    sys_config[config/sys_config.py] --> main

    main --> modes[Normalize Modes]
    main --> paths[Create Run Directory]
    main --> split[Resolve Dataset Splits]
    main --> preprocess[Run Preprocessing]
    main --> model[Create Model]
    main --> train[Run Training]
    main --> eval[Run Eval]
    selected_run[Selected Eval Run] --> test_tool[usecases/test.py]
    main --> summary[Save Run Summary]
    summary --> plots[Create Metric Plots]
    main --> manifests[Save Dataset Manifest Snapshot]
```

The main module decides which stages run, but it does not implement dataset parsing, image transformations, optimization, or metric calculations.

## Mode Flow

```mermaid
graph LR
    all[all] --> preprocess[preprocess]
    all --> train[train]
    all --> eval[eval]

    preprocess --> prepared[Preprocessed Dataset]
    prepared --> train
    train --> checkpoint[Checkpoint]
    checkpoint --> eval
```

- `preprocess`: when selected alone, derives train, eval, and test artifacts.
- `train`: consumes the selected dataset's training artifact.
- `eval`: selects a prediction threshold and records evaluation metrics.
- `all`: runs preprocess, train, and eval in order.

Final test is intentionally outside the normal mode list. `python -m usecases.test <run_id>` evaluates an explicitly selected, eval-completed run on the held-out test role.

## Orchestration Boundary

```mermaid
graph TB
    main[Main]

    main --> raw_loader[Raw Dataset Loader]
    main --> preprocess_module[Preprocessing]
    main --> processed_loader[Preprocessed Dataset Loader]
    main --> preflight[Training Preflight]
    main --> trainer[Trainer]
    main --> evaluator[Evaluator]
    main --> run_paths[Run Paths]
```

`config/usr_config.py` is the user-facing control surface for experiment choices, including the independent `postprocessing` component and its parameters. `config/sys_config.py` stores rarely changed system defaults such as artifact filenames, generated split policy, threshold-search defaults, and backward-compatible postprocessing defaults. Pipeline modules receive concrete values and objects from `main.py` rather than reading user configuration independently.

The `official` strategy preserves native roles: PanNuke fold1/fold2/fold3 become train/eval/test, while ConSep and CPM17 retain their native test folder and split only native training data for eval. The `generated` strategy recombines all native roles per source dataset and deterministically creates group-aware 70/15/15 roles with seed 42. Unsplit datasets use the same 70/15/15 mechanism as the official fallback.

Each run stores:

- `config.json`: the exact run configuration;
- `dataset_manifests.json`: the dataset/preprocessing manifest snapshot used by the run;
- `summary.json`: aggregate loss, semantic metrics, instance metrics when available, and threshold metadata.
- `plots/`: metric and resource-usage diagrams generated automatically as the final run step.

Run directory names use a compact type/model code convention:

```text
YYYYMMDD_HHMMSS_<PIPELINE_CODE>
```

Pipeline codes are written without separators. The format is `<train_dataset><eval_dataset><preprocess><model><postprocess>`, where dataset codes use two letters and the other components use one letter. For example, `PNCPTUC` means PanNuke train, CPM17 eval, tiled preprocessing, U-Net, connected components postprocessing. The same values are also stored in `summary.json` as `pipeline_code` and component-level code fields.

Current code mappings:

| Component | Code | Meaning |
|---|---:|---|
| Dataset | `CS` | ConSep |
| Dataset | `MS` | MoNuSeg |
| Dataset | `MC` | MoNuSAC |
| Dataset | `CP` | CPM17 |
| Dataset | `PN` | PanNuke |
| Dataset | `LZ` | Lizard |
| Dataset | `NI` | NuInsSeg |
| Preprocess | `N` | no tiling and no offline augmentation |
| Preprocess | `T` | tiling |
| Preprocess | `A` | offline augmentation |
| Preprocess | `B` | tiling and offline augmentation |
| Model | `U` | U-Net |
| Model | `D` | DistanceMapUNet |
| Model | `C` | CellViT |
| Postprocess | `C` | connected components |
| Postprocess | `W` | watershed |
| Postprocess | `N` | none or unknown |

## Related Documents

- [High-level architecture](highlevel_architecture.md)
- [Pipeline architecture](pipeline_architecture.md)
- [Datasets](datasets.md)
- [Preprocessing](preprocessing.md)
- [Training](training.md)
- [Evaluation](evaluation.md)
