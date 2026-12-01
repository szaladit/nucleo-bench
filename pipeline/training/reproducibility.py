"""Seed training independently of dataset splitting and GPU memory preflight."""

import os
import platform
import random

import numpy as np
import torch


def seed_training(seed):
    # Required by deterministic CUDA matrix multiplication; set before model use.
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True)


def training_environment(config, dataset_size, batches_per_epoch, device):
    return {
        "training_seed": config["training_seed"],
        "train_steps_per_epoch": config["train_steps_per_epoch"],
        "train_batch_size": config["train_batch_size"],
        "epochs": config["epochs"],
        "dataset_size": dataset_size,
        "batches_per_epoch": batches_per_epoch,
        "sampling": "epoch_seeded_permutations" if config["train_steps_per_epoch"] else "full_dataset_shuffle",
        "sampling_version": 1,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "torch": str(torch.__version__),
        "numpy": np.__version__,
        "cuda": torch.version.cuda,
        "cudnn": torch.backends.cudnn.version(),
        "device": str(device),
        "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
        "cudnn_deterministic": torch.backends.cudnn.deterministic,
        "cudnn_benchmark": torch.backends.cudnn.benchmark,
        "cublas_workspace_config": os.environ.get("CUBLAS_WORKSPACE_CONFIG"),
        "reproducibility_scope": "Same data, configuration, software and hardware; cross-platform bitwise equality is not guaranteed.",
    }
