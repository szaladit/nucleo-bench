CONFIG = {
    # preprocess, train, eval, process, or all
    "mode": ["all"],  # Selects pipeline stages to run. Use ["process"] for train and eval, ["all"] for preprocess, train, and eval, or combine individual stages.

    # preprocess settings
    # tiling settings
    "use_tiling": True,  # Enables splitting large images and masks into smaller patches. This reduces memory use and increases the number of training samples.
    "tile_size": 256,  # Height and width of each square tile in pixels. Values divisible by the model downsampling factor avoid shape mismatches.
    "tile_stride": 128,  # Pixel step between neighboring tiles. A smaller stride creates overlap and reduces border artifacts, but increases dataset size.
    # augmentation settings
    "use_augmentation": True,  # Generates the configured fixed geometric variants during preprocessing for the Train split.
    "offline_augmentation_variants": ["original", "hflip", "vflip", "rot90", "rot270"],  # Fixed variants saved during offline preprocessing. This explicitly increases the number of training samples.

    # model settings
    "model": "unet",  # Selects the model architecture to train or evaluate. Currently the project is built around U-Net.
    "in_channels": 3,  # Number of input image channels. RGB histology images use 3 channels.
    "out_channels": 1,  # Number of output channels produced by the model. A single channel is used for binary nucleus segmentation.

    # training settings
    "train_dataset": "consep",  # Dataset used for model training. ConSep uses its Train folder, MoNuSeg uses the full dataset.
    "epochs": 100,  # Number of full passes over the training dataset. More epochs can improve learning but may also lead to overfitting.
    "train_batch_size": 16,  # Number of training samples processed before one optimizer update. Larger batches can be faster but require more memory.
    "learning_rate": 1e-4,  # Step size used by the optimizer when updating model weights. Too high can destabilize training, too low can slow learning.

    # evaluation settings
    "eval_dataset": "monuseg",  # Dataset used for model evaluation. ConSep uses its Test folder, MoNuSeg uses the full dataset.
    "eval_batch_size": 16,  # Number of evaluation samples processed together. Evaluation uses less GPU memory because gradients are disabled.
    "prediction_threshold": 0.4,  # Probability threshold used to convert model output into a binary mask. Changing it affects false positives and false negatives.
    "save_eval_visuals": True,  # Enables saving visual comparison images during evaluation. This helps inspect model predictions beyond numeric metrics.
    "eval_visuals_limit": 4,  # Number of best and worst evaluation samples saved as visualizations.

    # resource monitoring settings
    "resource_sample_interval": 10,  # Number of processing steps between resource usage samples. Higher values reduce logging overhead.

    # plot settings
    "plot_epoch_selection_mode": "first_last",  # Selects train epochs for epoch-based plots. Use "first_last", "selected", or "all".
    "plot_first_epochs": 2,  # Number of earliest epochs shown when plot_epoch_selection_mode is "first_last".
    "plot_last_epochs": 2,  # Number of latest epochs shown when plot_epoch_selection_mode is "first_last".
    "plot_selected_epochs": [],  # Explicit epoch numbers shown when plot_epoch_selection_mode is "selected", for example [1, 5, 10].
    "plot_max_epochs_per_image": 4,  # Maximum number of epochs drawn on one epoch-based plot image.
}
