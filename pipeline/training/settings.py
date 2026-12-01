"""Training defaults and validation, usable without importing PyTorch."""


def apply_training_defaults(config):
    config.setdefault("train_steps_per_epoch", 0)
    config.setdefault("training_seed", 42)
    for key, maximum in (("train_steps_per_epoch", None), ("training_seed", 2**31 - 1)):
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{key} must be a nonnegative integer.")
        if maximum is not None and value > maximum:
            raise ValueError(f"{key} must be at most {maximum}.")
    return config
