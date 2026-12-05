from dataclasses import asdict, dataclass

from importlib import import_module


@dataclass(frozen=True)
class ModelCapabilities:
    requires_instance_targets: bool
    provides_distance_map: bool = False
    provides_star_distances: bool = False
    provides_hover_map: bool = False
    provides_flow_map: bool = False
    provides_nuclei_types: bool = False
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
    align_editor_left: bool = True

    def as_gui_dict(self):
        values = {key: value for key, value in asdict(self).items() if value is not None}
        values["options"] = list(self.options)
        return values


@dataclass(frozen=True)
class ModelDefinition:
    name: str
    display_name: str
    model_class_path: str
    capabilities: ModelCapabilities
    decoder_name: str
    target_builder_name: str
    loss_name: str
    config_fields: tuple[ModelConfigField, ...]
    constructor_keys: tuple[str, ...]

    @property
    def model_class(self):
        module, name = self.model_class_path.rsplit(".", 1)
        return getattr(import_module(module), name)


MODEL_REGISTRY = {
    "cellvit": ModelDefinition(
        name="cellvit",
        display_name="CellViT-HV ViT-256",
        model_class_path="models.cellvit.CellViT",
        decoder_name="cellvit",
        target_builder_name="cellvit_instance_hv",
        loss_name="cellvit_binary_ce_dice_plus_hv_mse_msge",
        constructor_keys=(
            "in_channels",
            "cellvit_embed_dim",
            "cellvit_depth",
            "cellvit_num_heads",
            "cellvit_num_nuclei_classes",
            "cellvit_num_tissue_classes",
            "cellvit_mlp_ratio",
            "cellvit_drop_rate",
            "cellvit_attention_drop_rate",
            "cellvit_drop_path_rate",
            "cellvit_decoder_scale",
        ),
        config_fields=(
            ModelConfigField(
                key="in_channels",
                label="Input channels",
                value_type="integer",
                default=3,
                minimum=3,
                maximum=3,
                step=1,
            ),
            ModelConfigField(
                key="cellvit_embed_dim",
                label="Transformer embedding dimension",
                value_type="integer",
                default=384,
                minimum=16,
                maximum=1280,
                step=16,
                description="The official CellViT-256 encoder uses 384 dimensions.",
            ),
            ModelConfigField(
                key="cellvit_depth",
                label="Transformer depth",
                value_type="integer",
                default=12,
                minimum=4,
                maximum=32,
                step=4,
            ),
            ModelConfigField(
                key="cellvit_num_heads",
                label="Attention heads",
                value_type="integer",
                default=6,
                minimum=1,
                maximum=32,
                step=1,
            ),
            ModelConfigField(
                key="cellvit_num_nuclei_classes",
                label="Nuclei classes including background",
                value_type="integer",
                default=2,
                minimum=2,
                maximum=64,
                step=1,
                description="Use 6 for the full PanNuke type head; shared binary datasets use 2.",
            ),
            ModelConfigField(
                key="cellvit_num_tissue_classes",
                label="Tissue classes",
                value_type="integer",
                default=1,
                minimum=1,
                maximum=64,
                step=1,
                description="The PanNuke reference uses 19; the shared dataset contract currently has no tissue labels.",
            ),
            ModelConfigField(
                key="cellvit_mlp_ratio",
                label="Transformer MLP ratio",
                value_type="float",
                default=4.0,
                minimum=1.0,
                maximum=8.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_drop_rate",
                label="Dropout",
                value_type="float",
                default=0.0,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_attention_drop_rate",
                label="Attention dropout",
                value_type="float",
                default=0.1,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_drop_path_rate",
                label="Drop-path rate",
                value_type="float",
                default=0.1,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_decoder_scale",
                label="Decoder width scale",
                value_type="float",
                default=1.0,
                minimum=0.125,
                maximum=2.0,
                align_editor_left=True,
                description="Use 1.0 for the reference architecture; smaller values are development-only variants.",
            ),
            ModelConfigField(
                key="cellvit_freeze_encoder_epochs",
                label="Frozen encoder epochs",
                value_type="integer",
                default=0,
                minimum=0,
                maximum=10000,
                step=1,
                description="The published CellViT-256 configuration unfreezes its pretrained encoder at epoch 25.",
            ),
            ModelConfigField(
                key="cellvit_weight_decay",
                label="AdamW weight decay",
                value_type="float",
                default=0.0001,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_adam_beta1",
                label="AdamW beta 1",
                value_type="float",
                default=0.85,
                minimum=0.0,
                maximum=0.999999,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_adam_beta2",
                label="AdamW beta 2",
                value_type="float",
                default=0.95,
                minimum=0.0,
                maximum=0.999999,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_binary_ce_weight",
                label="Binary cross-entropy weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_binary_dice_weight",
                label="Binary Dice-loss weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_hv_mse_weight",
                label="HV MSE-loss weight",
                value_type="float",
                default=2.5,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_hv_msge_weight",
                label="HV MSGE-loss weight",
                value_type="float",
                default=8.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_type_ce_weight",
                label="Nuclei-type cross-entropy weight",
                value_type="float",
                default=0.0,
                minimum=0.0,
                align_editor_left=True,
                description="Enable only for datasets with stored nuclei type masks, such as PanNuke.",
            ),
            ModelConfigField(
                key="cellvit_type_dice_weight",
                label="Nuclei-type Dice-loss weight",
                value_type="float",
                default=0.0,
                minimum=0.0,
                align_editor_left=True,
                description="Enable only for datasets with stored nuclei type masks, such as PanNuke.",
            ),
            ModelConfigField(
                key="cellvit_marker_threshold",
                label="HV marker threshold",
                value_type="float",
                default=0.4,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellvit_min_size",
                label="Minimum predicted instance size",
                value_type="integer",
                default=10,
                minimum=0,
                maximum=10000,
                step=1,
            ),
            ModelConfigField(
                key="cellvit_sobel_kernel_size",
                label="HV Sobel kernel size",
                value_type="integer",
                default=21,
                minimum=3,
                maximum=31,
                step=2,
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_hover_map=True,
            provides_nuclei_types=True,
            output_kind="binary_nuclei_logits_hv_maps_and_optional_type_logits",
        ),
    ),
    "cellpose": ModelDefinition(
        name="cellpose",
        display_name="Cellpose v3 CPnet",
        model_class_path="models.cellpose.CellposeCPNet",
        decoder_name="cellpose",
        target_builder_name="cellpose_diffusion_flows",
        loss_name="cellpose_scaled_flow_mse_plus_cellprob_bce",
        constructor_keys=(
            "in_channels",
            "cellpose_base_channels",
            "cellpose_style_enabled",
            "cellpose_mean_diameter",
        ),
        config_fields=(
            ModelConfigField(
                key="in_channels",
                label="Input channels",
                value_type="integer",
                default=3,
                minimum=1,
                maximum=3,
                step=1,
                description="Official pretrained CPnet checkpoints normally use two selected channels; the NucleoBench RGB training preset uses three.",
            ),
            ModelConfigField(
                key="cellpose_base_channels",
                label="CPnet base channels",
                value_type="integer",
                default=32,
                minimum=8,
                maximum=128,
                step=8,
                description="Official CPnet uses 32, 64, 128 and 256 feature channels.",
            ),
            ModelConfigField(
                key="cellpose_style_enabled",
                label="Use style vector",
                value_type="boolean",
                default=True,
                description="Inject the normalized global CPnet style vector into decoder blocks.",
            ),
            ModelConfigField(
                key="cellpose_mean_diameter",
                label="Mean object diameter",
                value_type="float",
                default=30.0,
                minimum=1.0,
                maximum=1000.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellpose_flow_loss_weight",
                label="Flow MSE weight",
                value_type="float",
                default=0.5,
                minimum=0.0,
                align_editor_left=True,
                description="Official loss divides the MSE of 5x-scaled flows by two.",
            ),
            ModelConfigField(
                key="cellpose_probability_loss_weight",
                label="Cell probability BCE weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellpose_flow_threshold",
                label="Flow consistency threshold",
                value_type="float",
                default=0.4,
                minimum=0.0,
                maximum=10.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="cellpose_dynamics_iterations",
                label="Flow dynamics iterations",
                value_type="integer",
                default=200,
                minimum=1,
                maximum=5000,
                step=10,
            ),
            ModelConfigField(
                key="cellpose_min_size",
                label="Minimum predicted instance size",
                value_type="integer",
                default=15,
                minimum=0,
                maximum=100000,
                step=1,
            ),
            ModelConfigField(
                key="cellpose_max_size_fraction",
                label="Maximum instance fraction",
                value_type="float",
                default=0.4,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_flow_map=True,
            output_kind="cell_probability_logits_and_yx_flow_map",
        ),
    ),
    "hovernet": ModelDefinition(
        name="hovernet",
        display_name="HoVer-Net",
        model_class_path="models.hovernet.HoVerNet",
        decoder_name="hovernet",
        target_builder_name="hovernet_np_hv",
        loss_name="hovernet_np_ce_dice_plus_hv_mse_msge",
        constructor_keys=(
            "in_channels",
            "hovernet_mode",
            "hovernet_freeze_encoder",
        ),
        config_fields=(
            ModelConfigField(
                key="in_channels",
                label="Input channels",
                value_type="integer",
                default=3,
                minimum=3,
                maximum=3,
                step=1,
                description="The official HoVer-Net checkpoints use RGB input.",
            ),
            ModelConfigField(
                key="hovernet_mode",
                label="HoVer-Net geometry",
                value_type="choice",
                default="fast",
                options=("fast", "original"),
                description="Official fast mode uses 256→164; original mode uses 270→80.",
            ),
            ModelConfigField(
                key="hovernet_freeze_encoder",
                label="Freeze encoder",
                value_type="boolean",
                default=False,
                description="Matches the first official training phase when enabled.",
            ),
            ModelConfigField(
                key="hovernet_freeze_encoder_epochs",
                label="Frozen encoder epochs",
                value_type="integer",
                default=0,
                minimum=0,
                maximum=10000,
                step=1,
                description="Switches the HoVer-Net encoder to trainable after this epoch.",
            ),
            ModelConfigField(
                key="hovernet_np_ce_weight",
                label="NP cross-entropy weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="hovernet_np_dice_weight",
                label="NP Dice-loss weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="hovernet_hv_mse_weight",
                label="HV MSE-loss weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="hovernet_hv_msge_weight",
                label="HV gradient-loss weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="hovernet_target_min_size",
                label="Minimum target size",
                value_type="integer",
                default=30,
                minimum=0,
                maximum=10000,
                step=1,
                description="Official target generation removes crop fragments below 30 pixels.",
            ),
            ModelConfigField(
                key="hovernet_marker_threshold",
                label="HV marker threshold",
                value_type="float",
                default=0.4,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="hovernet_min_size",
                label="Minimum predicted instance size",
                value_type="integer",
                default=10,
                minimum=0,
                maximum=10000,
                step=1,
            ),
            ModelConfigField(
                key="hovernet_sobel_kernel_size",
                label="HV Sobel kernel size",
                value_type="integer",
                default=21,
                minimum=3,
                maximum=31,
                step=2,
                description="Official HoVer-Net postprocessing uses an odd 21x21 kernel.",
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_hover_map=True,
            output_kind="nuclei_class_logits_and_horizontal_vertical_maps",
        ),
    ),
    "stardist": ModelDefinition(
        name="stardist",
        display_name="StarDist 2D",
        model_class_path="models.stardist.StarDist2D",
        decoder_name="stardist",
        target_builder_name="stardist_2d",
        loss_name="stardist_bce_plus_masked_mae",
        constructor_keys=("in_channels", "n_rays", "base_filters", "depth"),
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
                key="n_rays",
                label="Number of rays",
                value_type="integer",
                default=32,
                minimum=3,
                maximum=256,
                step=1,
            ),
            ModelConfigField(
                key="base_filters",
                label="Base filters",
                value_type="integer",
                default=32,
                minimum=4,
                maximum=256,
                step=4,
            ),
            ModelConfigField(
                key="depth",
                label="U-Net depth",
                value_type="integer",
                default=3,
                minimum=1,
                maximum=6,
                step=1,
            ),
            ModelConfigField(
                key="stardist_probability_loss_weight",
                label="Probability loss weight",
                value_type="float",
                default=1.0,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="stardist_distance_loss_weight",
                label="Radial loss weight",
                value_type="float",
                default=0.2,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="stardist_background_reg",
                label="Background regularization",
                value_type="float",
                default=0.0001,
                minimum=0.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="stardist_nms_threshold",
                label="Polygon NMS threshold",
                value_type="float",
                default=0.4,
                minimum=0.0,
                maximum=1.0,
                align_editor_left=True,
            ),
            ModelConfigField(
                key="stardist_boundary_exclusion",
                label="Boundary exclusion",
                value_type="integer",
                default=2,
                minimum=0,
                maximum=64,
                step=1,
            ),
            ModelConfigField(
                key="stardist_max_candidates",
                label="Maximum polygon candidates",
                value_type="integer",
                default=4096,
                minimum=1,
                maximum=100000,
                step=1,
                description="Safety ceiling for dense low-threshold predictions.",
            ),
        ),
        capabilities=ModelCapabilities(
            requires_instance_targets=True,
            provides_star_distances=True,
            output_kind="object_probability_and_radial_distances",
        ),
    ),
    "distancemap_unet": ModelDefinition(
        name="distancemap_unet",
        display_name="Distance-map U-Net",
        model_class_path="models.distancemap_unet.DistanceMapUNet",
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
        model_class_path="models.unet.UNet",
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


def apply_model_defaults(config, source_config=None):
    from pipeline.image_processing.settings import apply_classical_processing_defaults
    from pipeline.training.settings import apply_training_defaults

    apply_classical_processing_defaults(config, source_config=source_config)
    apply_training_defaults(config)
    definition = get_model_definition(config)
    for field in definition.config_fields:
        config.setdefault(field.key, field.default)

    def apply_tiling_default(key, value):
        if source_config is not None and key not in source_config:
            config[key] = value
        else:
            config.setdefault(key, value)

    if definition.name == "hovernet":
        output_size = 80 if config.get("hovernet_mode") == "original" else 164
        apply_tiling_default("tiling_strategy", "center_valid")
        apply_tiling_default("tile_output_size", output_size)
        apply_tiling_default("tile_padding_mode", "reflect")
    else:
        apply_tiling_default("tiling_strategy", "overlap_average")
        if "tile_size" in config:
            apply_tiling_default("tile_output_size", int(config["tile_size"]))
        apply_tiling_default("tile_padding_mode", "constant")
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
    if definition.name == "hovernet":
        mode = config["hovernet_mode"]
        expected_tile_size, output_size = (
            (270, 80) if mode == "original" else (256, 164)
        )
        if "use_tiling" in config and not bool(config["use_tiling"]):
            raise ValueError("HoVer-Net requires tiled input with its model-native geometry.")
        if "tile_size" in config and int(config["tile_size"]) != expected_tile_size:
            raise ValueError(
                f"HoVer-Net {mode} mode requires tile_size={expected_tile_size}."
            )
        if "tile_stride" in config and int(config["tile_stride"]) > output_size:
            raise ValueError(
                f"HoVer-Net {mode} mode requires tile_stride <= {output_size}."
            )
        if config.get("tiling_strategy") != "center_valid":
            raise ValueError("HoVer-Net requires tiling_strategy='center_valid'.")
        if int(config.get("tile_output_size", output_size)) != output_size:
            raise ValueError(
                f"HoVer-Net {mode} mode requires tile_output_size={output_size}."
            )
        sobel_size = int(config["hovernet_sobel_kernel_size"])
        if sobel_size % 2 == 0:
            raise ValueError("hovernet_sobel_kernel_size must be odd.")
    if definition.name == "cellvit":
        embed_dim = int(config["cellvit_embed_dim"])
        num_heads = int(config["cellvit_num_heads"])
        if embed_dim % num_heads != 0:
            raise ValueError("cellvit_embed_dim must be divisible by cellvit_num_heads.")
        if int(config["cellvit_depth"]) % 4 != 0:
            raise ValueError("cellvit_depth must be divisible by 4 for the four skip levels.")
        if "tile_size" in config and int(config["tile_size"]) % 16 != 0:
            raise ValueError("CellViT requires tile_size to be divisible by 16.")
        sobel_size = int(config["cellvit_sobel_kernel_size"])
        if sobel_size % 2 == 0:
            raise ValueError("cellvit_sobel_kernel_size must be odd.")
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
