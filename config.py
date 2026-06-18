CONFIG = {
    # preprocess, train, eval, process, or all
    "mode": ["all"],  # Selects pipeline stages to run. Use ["process"] for train and eval, ["all"] for preprocess, train, and eval, or combine individual stages.

    # dataset settings
    "train_dataset": "consep",  # Dataset used for model training. ConSep uses its Train folder, MoNuSeg uses the full dataset.
    "eval_dataset": "consep",  # Dataset used for model evaluation. ConSep uses its Test folder, MoNuSeg uses the full dataset.
    "preprocess_dataset": "consep",  # Dataset whose configured splits are generated during the preprocess stage.
    "dataset_root": "datasets",  # Root directory where the datasets are stored. Keeping this configurable makes the project easier to move.

    # preprocess settings
    # tiling settings
    "use_tiling": True,  # Enables splitting large images and masks into smaller patches. This reduces memory use and increases the number of training samples.
    "tile_size": 256,  # Height and width of each square tile in pixels. Values divisible by the model downsampling factor avoid shape mismatches.
    "tile_stride": 128,  # Pixel step between neighboring tiles. A smaller stride creates overlap and reduces border artifacts, but increases dataset size.
    # augmentation settings
    "use_augmentation": True,  # Enables random training-time transformations on image and mask patches. This improves robustness and reduces overfitting.
    "augmentation_flip_probability": 0.5,  # Probability of applying each horizontal or vertical flip. The same geometric change is applied to the image and mask.
    "offline_augmentation_variants": ["original", "hflip", "vflip", "rot90", "rot270"],  # Fixed variants saved during offline preprocessing. This explicitly increases the number of training samples.
    # preprocessed data settings
    "use_preprocessed_data": True,  # Loads already generated preprocessed images instead of original dataset files. Use this when preprocessing has already been run.
    "preprocessed_root": "generated_files/preprocessed_dataset",  # Root directory where generated preprocessed images and masks are saved. This directory is ignored by Git.
    "preprocess_splits": ["Train", "Test"],  # Dataset splits generated when running preprocess mode. Training variants are augmented, evaluation variants should usually stay original.
    "preprocess_overwrite": True,  # Allows preprocessing to overwrite existing generated files. Disable it to keep manually edited preprocessed outputs.

    # model settings
    "model": "unet",  # Selects the model architecture to train or evaluate. Currently the project is built around U-Net.
    "in_channels": 3,  # Number of input image channels. RGB histology images use 3 channels.
    "out_channels": 1,  # Number of output channels produced by the model. A single channel is used for binary nucleus segmentation.

    # training settings
    "epochs": 1,  # Number of full passes over the training dataset. More epochs can improve learning but may also lead to overfitting.
    "train_batch_size": 16,  # Number of training samples processed before one optimizer update. Larger batches can be faster but require more memory.
    "eval_batch_size": 16,  # Number of evaluation samples processed together. Evaluation uses less GPU memory because gradients are disabled.
    "learning_rate": 1e-4,  # Step size used by the optimizer when updating model weights. Too high can destabilize training, too low can slow learning.

    # evaluation settings
    # metric settings
    "evaluation_metrics": ["all"],  # Selects which metrics to compute, such as dice, iou, or all. These quantify segmentation quality from different viewpoints.
    # prediction settings
    "prediction_threshold": 0.4,  # Probability threshold used to convert model output into a binary mask. Changing it affects false positives and false negatives.
    # visual output settings
    "save_eval_visuals": True,  # Enables saving visual comparison images during evaluation. This helps inspect model predictions beyond numeric metrics.
    "eval_visuals_limit": 4,  # Number of best and worst evaluation samples saved as visualizations.
    "eval_visuals_metric": "dice",  # Based on the selected metric, find the best and worst evaluation visualizations.
    "eval_visuals_dirname": "eval_visuals",  # Subdirectory name for evaluation overlay images inside the current run folder.
    # run output settings
    "runs_root": "generated_files/runs",  # Root directory where each execution gets its own timestamped output folder.
    "train_metrics_filename": "train_metrics.csv",  # CSV file name for per-step training loss values inside the current run folder.
    "eval_metrics_filename": "eval_metrics.csv",  # CSV file name for per-sample evaluation metrics inside the current run folder.
    "summary_filename": "summary.json",  # JSON file name for mean loss and evaluation metrics inside the current run folder.
    "config_snapshot_filename": "config.json",  # JSON file name for the effective configuration used by the current run.
    "checkpoint_filename": "checkpoint.pth",  # File name used to save model weights inside each run folder.
    "checkpoint": "",  # Optional checkpoint path for eval-only runs. Leave empty to use checkpoint_run or the latest checkpoint.
    "checkpoint_run": "",  # Optional run directory or run ID for eval-only runs. Leave empty to use the latest checkpoint.
    # resource monitoring settings
    "train_resource_usage_filename": "train_resource_usage.csv",  # CSV file name for training CPU, RAM, elapsed time, and optional GPU memory samples.
    "eval_resource_usage_filename": "eval_resource_usage.csv",  # CSV file name for evaluation CPU, RAM, elapsed time, and optional GPU memory samples.
    "resource_sample_interval": 10,  # Number of processing steps between resource usage samples. Higher values reduce logging overhead.
    # plot settings
    "plot_epoch_selection_mode": "first_last",  # Selects train epochs for epoch-based plots. Use "first_last", "selected", or "all".
    "plot_first_epochs": 2,  # Number of earliest epochs shown when plot_epoch_selection_mode is "first_last".
    "plot_last_epochs": 2,  # Number of latest epochs shown when plot_epoch_selection_mode is "first_last".
    "plot_selected_epochs": [],  # Explicit epoch numbers shown when plot_epoch_selection_mode is "selected", for example [1, 5, 10].
    "plot_max_epochs_per_image": 4,  # Maximum number of epochs drawn on one epoch-based plot image.
}
