import math


CONFIG = {
    # pipeline mode settings
    "mode": ["all"],  # "all" runs preprocess/train/eval. Final test is started explicitly with python -m usecases.test.

    # preprocessing settings
    "image_preprocessing_enabled": None,  # GUI Enable switch; None keeps legacy single-filter behavior.
    "image_preprocessing_steps": [],  # Ordered algorithm/amount/parameters steps, edited in Image Preprocessing Settings.
    # dataset split
    "split_strategy": "official",  # Use "official" for native dataset folds when available; use "generated" for deterministic 70/15/15 splitting.
    # image enhancement: applied to the full native source copy before split, tiling and augmentation
    "preprocessing_filter": "none",  # none, clahe, median, negate, gamma, logarithmic, grayscale, equalize, average, gaussian, sobel, laplacian, erosion, dilation, opening, closing.
    "clahe_clip_limit": 2.0,  # Positive CLAHE contrast limit; only the Lab luminance channel is equalized.
    "clahe_grid_size": 8,  # Number of CLAHE grid cells along each image dimension.
    "median_kernel_size": 3,  # Odd kernel width in pixels, at least 3.
    "gamma": 1.0,  # Exponent in (value/255)^gamma, as in the C# coursework.
    "logarithmic_coefficient": 255.0 / math.log(256.0),
    "filter_radius": 1,  # Average/Gaussian radius, 1..10; kernel width = 2*radius+1.
    "gaussian_sigma": 1.0,
    "morphology_kernel_size": 3,  # Odd width for RGB intensity morphology.
    "preprocessing_save_histogram": False,  # Separate numerical/PNG analysis, never a training image.
    "preprocessing_save_feature_points": False,
    "preprocessing_feature_threshold": 40,  # Gradient threshold in the original 0..255 scale.
    "preprocessing_diagnostics_limit": 4,  # Maximum original images per split; 0 disables analysis output.
    # tiling
    "use_tiling": True,  # Enables splitting large images and masks into smaller patches. This reduces memory use and increases the number of training samples.
    "tiling_strategy": "overlap_average",  # overlap_average blends complete tile outputs; center_valid stitches only the model's valid central output region.
    "tile_size": 256,  # Height and width of each square tile in pixels. Values divisible by the model downsampling factor avoid shape mismatches.
    "tile_stride": 192,  # Pixel step between neighboring tiles. A smaller stride creates bigger overlap and reduces border artifacts, but increases dataset size.
    "tile_output_size": 256,  # Spatial size produced by one tile. It equals tile_size for overlap_average and may be smaller for center_valid models.
    "tile_padding_mode": "constant",  # Border padding used during whole-image tiled inference: constant, reflect, edge, or symmetric.
    # augmentation
    "use_augmentation": False,  # Generates the configured fixed geometric variants during preprocessing for the Train split.
    "offline_augmentation_variants": ["original", "hflip", "vflip", "rot90", "rot270"],  # Fixed variants saved during offline preprocessing. This explicitly increases the number of training samples.

    # training settings
    # model
    "model": "distancemap_unet",  # Selects the model architecture. Available: cellpose, cellvit, distancemap_unet, hovernet, stardist, unet.
    "in_channels": 3,  # Number of input image channels. RGB histology images use 3 channels.
    "out_channels": 1,  # Number of output channels produced by the model. A single channel is used for binary nucleus segmentation.
    "distance_loss_weight": 1.0,  # Weight of the auxiliary distance-map MSE loss used by distancemap_unet.
    # optimization
    "train_dataset": "consep",  # Dataset used for model training. Available: all_dataset, consep, monuseg, monusac, cpm17, pannuke, lizard, nuinsseg.
    "epochs": 1,  # Number of full passes over the training dataset. More epochs can improve learning but may also lead to overfitting.
    "train_batch_size": 16,  # Number of training samples processed before one optimizer update. Larger batches can be faster but require more memory.
    "train_steps_per_epoch": 0,  # 0 visits the full dataset; a positive value sets the exact number of batches per epoch.
    "training_seed": 42,  # Seeds model initialization and training sampling independently of the dataset split seed.
    "learning_rate": 1e-4,  # Step size used by the optimizer when updating model weights. Too high can destabilize training, too low can slow learning.

    # postprocessing settings
    # instance extraction
    "postprocessing": "watershed",  # Instance extraction component. Available: cellpose, cellvit, connected_components, hovernet, stardist, watershed.
    "instance_min_size": 8,  # Removes predicted instances smaller than this many pixels. Use 0 to disable filtering.
    # optional scalar-map processing before thresholding or native reconstruction
    "postprocessing_filter": "none",  # Same algorithm choices as preprocessing_filter; operates only on decoded predictions.
    "postprocessing_clahe_clip_limit": 2.0,
    "postprocessing_clahe_grid_size": 8,
    "postprocessing_median_kernel_size": 3,
    "postprocessing_gamma": 1.0,
    "postprocessing_logarithmic_coefficient": 255.0 / math.log(256.0),
    "postprocessing_filter_radius": 1,
    "postprocessing_gaussian_sigma": 1.0,
    "postprocessing_morphology_kernel_size": 3,
    "postprocessing_save_histogram": False,
    "postprocessing_save_feature_points": False,
    "postprocessing_feature_threshold": 40,
    "postprocessing_diagnostics_limit": 4,
    # classical cleanup: used by connected_components and watershed only
    "threshold_method": "fixed",  # fixed: selected on eval; otsu: automatic 16-bit histogram threshold per image.
    "morphology_opening_size": 0,  # Odd elliptical kernel width in pixels; 0 disables opening.
    "morphology_closing_size": 0,  # Odd elliptical kernel width in pixels; 0 disables closing (after opening).
    "fill_holes": False,  # Fill enclosed background after opening/closing, before instance extraction.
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
