CONFIG = {
    # preprocess, train, eval, process, or all
    "mode": ["process"],  # Selects pipeline stages to run. Use ["process"] for train and eval, ["all"] for preprocess, train, and eval, or combine individual stages.

    # dataset settings
    "dataset": "monuseg",  # Selects which dataset loader to use, such as consep or monuseg. This determines the image and annotation format.
    "dataset_root": "datasets",  # Root directory where the datasets are stored. Keeping this configurable makes the project easier to move.
    "train_split": "Train",  # Dataset split used for model training. The model updates its weights using samples from this split.
    "eval_split": "Test",  # Dataset split used for evaluation. This should contain data not used for training to measure generalization.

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
    "use_preprocessed_data": False,  # Loads already generated preprocessed images instead of original dataset files. Use this when preprocessing has already been run.
    "preprocessed_root": "datasets/processed",  # Root directory where generated preprocessed images and masks are saved. This directory is ignored by Git.
    "preprocess_splits": ["Train", "Test"],  # Dataset splits generated when running preprocess mode. Training variants are augmented, evaluation variants should usually stay original.
    "preprocess_overwrite": True,  # Allows preprocessing to overwrite existing generated files. Disable it to keep manually edited preprocessed outputs.

    # model settings
    "model": "unet",  # Selects the model architecture to train or evaluate. Currently the project is built around U-Net.
    "in_channels": 3,  # Number of input image channels. RGB histology images use 3 channels.
    "out_channels": 1,  # Number of output channels produced by the model. A single channel is used for binary nucleus segmentation.

    # training settings
    "epochs": 10,  # Number of full passes over the training dataset. More epochs can improve learning but may also lead to overfitting.
    "batch_size": 2,  # Number of samples processed before one optimizer update. Larger batches can be faster but require more memory.
    "learning_rate": 1e-4,  # Step size used by the optimizer when updating model weights. Too high can destabilize training, too low can slow learning.

    # evaluation settings
    "evaluation_metrics": ["dice"],  # Selects which metrics to compute, such as dice, iou, f1, or all. These quantify segmentation quality from different viewpoints.
    "save_eval_visuals": True,  # Enables saving visual comparison images during evaluation. This helps inspect model predictions beyond numeric metrics.
    "eval_visuals_limit": 10,  # Number of best and worst evaluation samples saved as visualizations.
    "eval_visuals_metric": "dice",  # Metric used to select the best and worst evaluation visualizations.
    "prediction_threshold": 0.4,  # Probability threshold used to convert model output into a binary mask. Changing it affects false positives and false negatives.
    "runs_root": "outputs/runs",  # Root directory where each execution gets its own timestamped output folder.
    "train_metrics_filename": "train_metrics.csv",  # CSV file name for per-step training loss values inside the current run folder.
    "eval_metrics_filename": "eval_metrics.csv",  # CSV file name for per-sample evaluation metrics inside the current run folder.
    "resource_usage_filename": "resource_usage.csv",  # CSV file name for CPU, RAM, elapsed time, and optional GPU memory samples inside the current run folder.
    "eval_visuals_dirname": "eval_visuals",  # Subdirectory name for evaluation overlay images inside the current run folder.
    "resource_sample_interval": 10,  # Number of processing steps between resource usage samples. Higher values reduce logging overhead.

    # checkpoint settings
    "checkpoint_path": "checkpoint.pth",  # File path used to save or load model weights. Checkpoints allow training results to be reused later.
}
