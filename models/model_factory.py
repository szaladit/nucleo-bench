from dataclasses import asdict, dataclass

from models.distancemap_unet import DistanceMapUNet
from models.unet import UNet


@dataclass(frozen=True)
class ModelCapabilities:
    requires_instance_targets: bool
    provides_distance_map: bool = False
    output_kind: str = "semantic_logits"


@dataclass(frozen=True)
class ModelConfigField:
    key: str
    label: str
    value_type: str
    default: object
    description: str = ""
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    options: tuple[str, ...] = ()
    align_editor_left: bool = False

    def as_gui_dict(self):
        values = {key: value for key, value in asdict(self).items() if value is not None}
        values["options"] = list(self.options)
        return values


@dataclass(frozen=True)
class ModelDefinition:
    name: str
    display_name: str
    model_class: type
    capabilities: ModelCapabilities
    decoder_name: str
    target_builder_name: str
    loss_name: str
    config_fields: tuple[ModelConfigField, ...]
    constructor_keys: tuple[str, ...]


MODEL_REGISTRY = {
    "distancemap_unet": ModelDefinition(
        name="distancemap_unet",
        display_name="Distance-map U-Net",
        model_class=DistanceMapUNet,
        decoder_name="distance_unet",
        target_builder_name="instance_distance_map",
        loss_name="bce_plus_distance_mse",
        constructor_keys=("in_channels", "out_channels"),
        config_fields=(
            ModelConfigField(
                key="in_channels",
                label="Input channels",
                value_type="integer",
                default=3,
                minimum=1,
                maximum=16,
                step=1,
            ),
            ModelConfigField(
                key="out_channels",
                label="Output channels",
                value_type="integer",
                default=1,
                minimum=1,
                maximum=16,
                step=1,
            ),
            ModelConfigField(
                key="distance_loss_weight",
                label="Distance loss weight",
                value_type="float",
                default=1.0,
                description="Weight of the model-native distance-map loss.",
                minimum=0.0,
                align_editor_left=True,
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_distance_map=True,
            output_kind="semantic_and_distance_logits",
        ),
    ),
    "unet": ModelDefinition(
        name="unet",
        display_name="U-Net",
        model_class=UNet,
        decoder_name="unet",
        target_builder_name="semantic_mask",
        loss_name="binary_cross_entropy",
        constructor_keys=("in_channels", "out_channels"),
        config_fields=(
            ModelConfigField(
                key="in_channels",
                label="Input channels",
                value_type="integer",
                default=3,
                minimum=1,
                maximum=16,
                step=1,
            ),
            ModelConfigField(
                key="out_channels",
                label="Output channels",
                value_type="integer",
                default=1,
                minimum=1,
                maximum=16,
                step=1,
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=False,
        ),
    ),
}


def get_available_model_names():
    return sorted(MODEL_REGISTRY.keys())


def get_model_config_schema(model_or_config):
    definition = get_model_definition(model_or_config)
    return [field.as_gui_dict() for field in definition.config_fields]


def apply_model_defaults(config):
    definition = get_model_definition(config)
    for field in definition.config_fields:
        config.setdefault(field.key, field.default)
    return config


def validate_model_config(config):
    definition = get_model_definition(config)
    for field in definition.config_fields:
        if field.key not in config:
            raise ValueError(f"Missing model setting '{field.key}' for {definition.name}.")
        value = config[field.key]
        if field.value_type == "integer" and (isinstance(value, bool) or not isinstance(value, int)):
            raise TypeError(f"Model setting '{field.key}' must be an integer.")
        if field.value_type == "float" and (
            isinstance(value, bool) or not isinstance(value, (int, float))
        ):
            raise TypeError(f"Model setting '{field.key}' must be numeric.")
        if field.value_type == "boolean" and not isinstance(value, bool):
            raise TypeError(f"Model setting '{field.key}' must be boolean.")
        if field.value_type in {"string", "choice"} and not isinstance(value, str):
            raise TypeError(f"Model setting '{field.key}' must be a string.")
        if field.value_type == "choice" and value not in field.options:
            raise ValueError(
                f"Model setting '{field.key}' must be one of: {', '.join(field.options)}."
            )
        if field.minimum is not None and value < field.minimum:
            raise ValueError(f"Model setting '{field.key}' must be at least {field.minimum}.")
        if field.maximum is not None and value > field.maximum:
            raise ValueError(f"Model setting '{field.key}' must be at most {field.maximum}.")
    return config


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
    effective_config = dict(config)
    apply_model_defaults(effective_config)
    definition = get_model_definition(effective_config)
    validate_model_config(effective_config)
    constructor_arguments = {
        key: effective_config[key] for key in definition.constructor_keys
    }
    return definition.model_class(**constructor_arguments)
