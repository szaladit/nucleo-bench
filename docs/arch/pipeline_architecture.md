# Pipeline Architecture

This document is a living map of the project. Its goal is to keep the codebase understandable while the system grows from a single segmentation model into an experiment framework for comparing and combining multiple models.

For the experiment-framework view, see [highlevel_architecture.md](highlevel_architecture.md).
For module details, see [main.md](main.md), [datasets.md](datasets.md), [preprocessing.md](preprocessing.md), [training.md](training.md), [evaluation.md](evaluation.md), [postprocessing.md](postprocessing.md), and [inference.md](inference.md).

## Current High-Level Pipeline

```mermaid
graph LR
    config["config/usr_config.py"] --> main["main.py"]
    sys_config["config/sys_config.py"] --> main

    main --> preprocess["Preprocess"]
    main --> train["Train"]
    main --> eval["Eval"]
    selected_run["Selected Eval Run"] --> test_tool["usecases/test.py"]
    test_tool --> test["Test"]

    preprocess --> preprocessed["Preprocessed Dataset"]
    preprocess --> dataset_manifest["dataset_manifest.json"]
    preprocessed --> train
    preprocessed --> eval
    preprocessed --> test
    dataset_manifest --> eval

    train --> checkpoint["checkpoint.pth"]
    checkpoint --> eval
    checkpoint --> test
    checkpoint --> predict["usecases/predict.py"]

    postprocess_config["Postprocessor Registry + Config"] --> eval
    postprocess_config --> test
    postprocess_config --> predict

    train --> train_metrics["train_metrics.csv"]
    eval --> eval_metrics["eval_metrics.csv"]
    eval --> threshold_search["threshold_search.csv"]
    test --> test_metrics["test_metrics.csv"]
    test --> summary["summary.json"]
    eval --> visuals["eval_visuals"]
    predict --> predictions["generated_files/predictions"]

    train_metrics --> plots["tools/plot_metrics.py"]
    eval_metrics --> plots
    test_metrics --> plots
```

## Stage Responsibilities

```mermaid
graph TB
    subgraph P["Preprocess"]
        p1["Load raw dataset"]
        p2["Tile images and masks"]
        p3["Apply offline variants"]
        p4["Save image/mask/instance-mask pairs"]
        p5["Remove empty-annotation samples"]
        p6["Validate file sets and update manifest"]
    end

    subgraph T["Train"]
        t1["Load training dataset"]
        t2["Build model"]
        t3["Run CUDA memory preflight"]
        t4["Train epochs"]
        t5["Log loss and resource usage"]
        t6["Save checkpoint"]
    end

    subgraph E["Eval"]
        e1["Load evaluation dataset"]
        e2["Load or reuse checkpoint"]
        e3["Predict masks"]
        e4["Search semantic threshold"]
        e5["Apply configured postprocessor"]
        e6["Compute eval metrics"]
        e7["Save visual comparisons"]
        e8["Save summary"]
    end

    subgraph X["Test"]
        x1["Load test dataset"]
        x2["Predict with fixed eval threshold"]
        x3["Compute final metrics"]
        x4["Save test artifacts and summary"]
    end

    P --> T --> E
    E -. explicit run selection .-> X
```

## Artifact Interface

The stages should communicate primarily through artifacts on disk, not through hidden in-memory state. This makes older runs reusable and comparable.

```mermaid
graph LR
    raw["datasets/"] --> preprocess["Preprocess"]

    preprocess --> pp_train["training dataset artifact"]
    preprocess --> pp_eval["eval dataset artifact"]
    preprocess --> pp_test["test dataset artifact"]

    pp_train --> train["Train"]
    train --> run_dir["timestamped run directory"]

    run_dir --> cfg["config.json"]
    run_dir --> manifests["dataset_manifests.json"]
    run_dir --> ckpt["checkpoint.pth"]
    run_dir --> train_csv["train_metrics.csv"]
    run_dir --> train_res["train_resource_usage.csv"]

    ckpt --> eval["Eval"]
    pp_eval --> eval

    eval --> eval_csv["eval_metrics.csv"]
    eval --> threshold_csv["threshold_search.csv"]
    eval --> eval_res["eval_resource_usage.csv"]
    eval --> eval_visuals["eval_visuals"]
    eval --> selected_run["Selected Eval Run"]
    selected_run --> test_tool["usecases/test.py"]
    test_tool --> test["Test"]
    pp_test --> test
    test --> test_csv["test_metrics.csv"]
    test --> test_res["test_resource_usage.csv"]
    test --> test_visuals["test_visuals"]
    test --> summary["summary.json"]
```

## Current Module Map

```mermaid
graph TB
    main["main.py"] --> config["config/usr_config.py"]
    main --> sys_config["config/sys_config.py"]
    main --> loader["datasets/dataset_loader.py"]
    main --> tiled["pipeline/preprocessing/tiling.py"]
    main --> preprocess_mod["pipeline/preprocessing/preprocess_dataset.py"]
    main --> preflight["pipeline/training/preflight.py"]
    main --> trainer["pipeline/training/trainer.py"]
    main --> evaluator["pipeline/evaluation/evaluator.py"]
    main --> paths["utils/run_paths.py"]

    loader --> consep["datasets/dataset_parsers/consep_parser.py"]
    loader --> cpm17["datasets/dataset_parsers/cpm17_parser.py"]
    loader --> monuseg["datasets/dataset_parsers/monuseg_parser.py"]
    loader --> monusac["datasets/dataset_parsers/monusac_parser.py"]
    loader --> pannuke["datasets/dataset_parsers/pannuke_parser.py"]
    loader --> lizard["datasets/dataset_parsers/lizard_parser.py"]
    loader --> nuinsseg["datasets/dataset_parsers/nuinsseg_parser.py"]
    loader --> pre_ds["datasets/dataset_parsers/preprocessed_parser.py"]

    trainer --> unet["models/unet.py"]
    trainer --> dist_unet["models/distancemap_unet.py"]
    evaluator --> metrics["pipeline/evaluation/metrics.py"]
    evaluator --> instance_metrics["pipeline/evaluation/instance_metrics.py"]
    evaluator --> viz["pipeline/evaluation/visualization.py"]
    main --> manifests_mod["utils/dataset_manifest.py"]

    tools_plot["tools/plot_metrics.py"] --> runs["generated_files/runs"]
    tools_compare["tools/compare_runs.py"] --> runs
    tools_reeval["tools/reevaluate_run.py"] --> runs
    tools_analyze["tools/analyze_image_quality.py"] --> images["image folders"]
```

## Target Direction

The long-term thesis goal is to compare 4-5 segmentation models and then create a better pipeline from selected strengths of those models. For that, the model should become a replaceable component, and the run should become the basic comparison unit.

```mermaid
graph LR
    config["Experiment Config"] --> registry["Model Registry"]

    registry --> m1["U-Net"]
    registry --> m2["Model 2"]
    registry --> m3["Model 3"]
    registry --> m4["Model 4"]

    m1 --> r1["Run A"]
    m2 --> r2["Run B"]
    m3 --> r3["Run C"]
    m4 --> r4["Run D"]

    r1 --> compare["Compare Runs"]
    r2 --> compare
    r3 --> compare
    r4 --> compare

    compare --> ranking["Metrics Ranking"]
    compare --> plots["Comparison Plots"]
    compare --> candidates["Candidate Ensemble / Hybrid Pipeline"]
```

## Proposed Future Blocks

```mermaid
graph LR
    preprocess_py["preprocess.py"] --> preprocessed["Preprocessed Dataset"]
    preprocessed --> train_py["train.py"]
    train_py --> checkpoint["Checkpoint"]
    checkpoint --> eval_py["eval.py"]
    eval_py --> run_outputs["Metrics / Visuals / Summary"]

    checkpoint --> predict_py["predict.py"]
    predict_py --> predictions["Prediction Masks"]
    predictions --> ensemble["Ensemble / Hybrid"]
    ensemble --> eval_ensemble["Evaluate Ensemble"]

    run_outputs --> compare_py["tools/compare_runs.py"]
    eval_ensemble --> compare_py
```

## Design Principles

- `preprocess`, `train`, `eval`, and `test` should be independently runnable black boxes.
- The interface between blocks should be explicit artifacts: datasets, checkpoints, metrics, summaries, and visual outputs.
- Dataset cache reuse should be controlled by manifests rather than by implicit folder state.
- Model architecture and postprocessing strategy should be selected independently through configuration, not hard-coded into training, evaluation, or prediction.
- A run directory should contain enough information to understand and compare the experiment later.
- Utility scripts belong in `tools/`; reusable pipeline logic belongs in package modules.
