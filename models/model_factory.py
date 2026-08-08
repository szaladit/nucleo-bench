from models.distancemap_unet import DistanceMapUNet
from models.unet import UNet


MODEL_REGISTRY = {
    "distancemap_unet": DistanceMapUNet,
    "unet": UNet,
}


def get_available_model_names():
    return sorted(MODEL_REGISTRY.keys())


def create_model(config):
    model_name = config["model"].lower()

    if model_name not in MODEL_REGISTRY:
        available_models = ", ".join(get_available_model_names())
        raise ValueError(f"Unknown model: {model_name}. Available models: {available_models}")

    model_cls = MODEL_REGISTRY[model_name]
    return model_cls(
        in_channels=config["in_channels"],
        out_channels=config["out_channels"],
    )
