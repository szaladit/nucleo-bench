CONFIG = {
    # train, eval, or both
    "mode": "both",

    # dataset settings
    "dataset": "consep",  # consep or monuseg
    "dataset_root": "datasets",
    "train_split": "Train",
    "eval_split": "Test",

    # model settings
    "model": "unet",
    "in_channels": 3,
    "out_channels": 1,

    # training settings
    "epochs": 1,
    "batch_size": 2,
    "learning_rate": 1e-4,

    # evaluation settings
    "evaluation_metrics": ["dice"],  # dice, iou, f1, or all
    "save_eval_visuals": True,
    "eval_visuals_dir": "outputs/eval_visuals",
    "eval_visuals_limit": 10,
    "prediction_threshold": 0.5,

    # checkpoint settings
    "checkpoint_path": "checkpoint.pth",
}
