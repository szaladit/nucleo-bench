from dataclasses import dataclass

from models.distancemap_unet import DistanceMapUNet
from models.unet import UNet


@dataclass(frozen=True)
class ModelCapabilities:
    requires_instance_targets: bool
    provides_distance_map: bool = False


@dataclass(frozen=True)
class ModelDefinition:
    model_class: type
    capabilities: ModelCapabilities
    decoder_name: str


MODEL_REGISTRY = {
    "distancemap_unet": ModelDefinition(
        model_class=DistanceMapUNet,
        decoder_name="distance_unet",
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_distance_map=True,
        ),
    ),
    "unet": ModelDefinition(
        model_class=UNet,
        decoder_name="unet",
        capabilities=ModelCapabilities(
            requires_instance_targets=False,
        ),
    ),
}


def get_available_model_names():
    return sorted(MODEL_REGISTRY.keys())


def get_model_definition(model_or_config):
    if isinstance(model_or_config, dict):
        model_name = model_or_config["model"].lower()
    elif isinstance(model_or_config, str):
        model_name = str(model_or_config).lower()
    else:
        for definition in MODEL_REGISTRY.values():
            if isinstance(model_or_config, definition.model_class):
                return definition
        model_name = type(model_or_config).__name__.lower()

    if model_name not in MODEL_REGISTRY:
        available_models = ", ".join(get_available_model_names())
        raise ValueError(f"Unknown model: {model_name}. Available models: {available_models}")

    return MODEL_REGISTRY[model_name]


def create_model(config):
    definition = get_model_definition(config)
    return definition.model_class(
        in_channels=config["in_channels"],
        out_channels=config["out_channels"],
    )
