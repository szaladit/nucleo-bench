CONFIG = {
    # pipeline mode settings
    "mode": ["all"],  # "all" runs preprocess/train/eval. Final test is started explicitly with python -m usecases.test.

    # preprocessing settings
    # dataset split
    "split_strategy": "official",  # Use "official" for native dataset folds when available; use "generated" for deterministic 70/15/15 splitting.
    # tiling
    "use_tiling": True,  # Enables splitting large images and masks into smaller patches. This reduces memory use and increases the number of training samples.
    "tile_size": 256,  # Height and width of each square tile in pixels. Values divisible by the model downsampling factor avoid shape mismatches.
    "tile_stride": 192,  # Pixel step between neighboring tiles. A smaller stride creates bigger overlap and reduces border artifacts, but increases dataset size.
    # augmentation
    "use_augmentation": False,  # Generates the configured fixed geometric variants during preprocessing for the Train split.
    "offline_augmentation_variants": ["original", "hflip", "vflip", "rot90", "rot270"],  # Fixed variants saved during offline preprocessing. This explicitly increases the number of training samples.

    # training settings
    # model
    "model": "distancemap_unet",  # Selects the model architecture. Available: distancemap_unet, stardist, unet.
    "in_channels": 3,  # Number of input image channels. RGB histology images use 3 channels.
    "out_channels": 1,  # Number of output channels produced by the model. A single channel is used for binary nucleus segmentation.
    "distance_loss_weight": 1.0,  # Weight of the auxiliary distance-map MSE loss used by distancemap_unet.
    # optimization
    "train_dataset": "consep",  # Dataset used for model training. Available: all_dataset, consep, monuseg, monusac, cpm17, pannuke, lizard, nuinsseg.
    "epochs": 1,  # Number of full passes over the training dataset. More epochs can improve learning but may also lead to overfitting.
    "train_batch_size": 16,  # Number of training samples processed before one optimizer update. Larger batches can be faster but require more memory.
    "learning_rate": 1e-4,  # Step size used by the optimizer when updating model weights. Too high can destabilize training, too low can slow learning.

    # postprocessing settings
    # instance extraction
    "postprocessing": "watershed",  # Instance extraction component. Available: connected_components, watershed.
    "instance_min_size": 8,  # Removes predicted instances smaller than this many pixels. Use 0 to disable filtering.
    # watershed
    "instance_marker_threshold": 0.35,  # Marker threshold used by watershed when the model provides a distance map.
    "watershed_distance_threshold_ratio": 0.4,  # Marker ratio used by watershed when no learned distance map is available.

    # evaluation settings
    # dataset and inference
    "eval_dataset": "consep",  # Dataset used for threshold selection on eval and final measurement on test.
    "eval_batch_size": 16,  # Number of eval/test samples processed together. Gradients are disabled in both stages.
    # visualizations
    "save_eval_visuals": True,  # Saves visual comparisons for both eval and test samples.
    "eval_visuals_limit": 4,  # Number of best and worst samples saved per eval/test stage.

    # monitoring and plots settings
    # resource monitoring
    "resource_sample_interval": 10,  # Number of processing steps between resource usage samples. Higher values reduce logging overhead.
    # plots
    "plot_selected_epochs": [1, 30, 70, 100],  # Epoch numbers shown in epoch-based plots, for example [1, 5, 10].
    "plot_max_epochs_per_image": 4,  # Maximum number of epochs drawn on one epoch-based plot image.
}
