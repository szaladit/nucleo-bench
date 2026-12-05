"""Classical image-processing settings, independent of numerical runtimes."""

import math
from copy import deepcopy


PREPROCESSING_FILTERS = (
    "none", "clahe", "median", "negate", "gamma", "logarithmic", "grayscale",
    "equalize", "average", "gaussian", "sobel", "laplacian",
    "erosion", "dilation", "opening", "closing",
)
CLASSICAL_POSTPROCESSORS = {"connected_components", "watershed"}
DEFAULTS = {
    "image_preprocessing_enabled": None,  # None preserves historical single-filter configs.
    "image_preprocessing_steps": [],
    "preprocessing_filter": "none",
    "clahe_clip_limit": 2.0,
    "clahe_grid_size": 8,
    "median_kernel_size": 3,
    "threshold_method": "fixed",
    "morphology_opening_size": 0,
    "morphology_closing_size": 0,
    "fill_holes": False,
    "gamma": 1.0,
    "logarithmic_coefficient": 255.0 / math.log(256.0),
    "filter_radius": 1,
    "gaussian_sigma": 1.0,
    "morphology_kernel_size": 3,
    "postprocessing_filter": "none",
}

_IMAGE_PARAMETERS = (
    "clahe_clip_limit", "clahe_grid_size", "median_kernel_size", "gamma",
    "logarithmic_coefficient", "filter_radius", "gaussian_sigma", "morphology_kernel_size",
)
for _key in _IMAGE_PARAMETERS:
    DEFAULTS["postprocessing_" + _key] = DEFAULTS[_key]
for _stage in ("preprocessing", "postprocessing"):
    DEFAULTS.update({
        f"{_stage}_save_histogram": False,
        f"{_stage}_save_feature_points": False,
        f"{_stage}_feature_threshold": 40,
        f"{_stage}_diagnostics_limit": 4,
    })


def _integer(value, key, minimum=1, odd=False):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{key} must be an integer >= {minimum}.")
    if odd and value != 0 and value % 2 == 0:
        raise ValueError(f"{key} must be odd (or 0 to disable the operation).")
    return value


def _positive(value, key):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{key} must be finite and positive.")
    return float(value)


def processing_settings(config, stage="preprocessing"):
    if stage not in {"preprocessing", "postprocessing"}:
        raise ValueError("Unknown image-processing stage.")
    prefix = "" if stage == "preprocessing" else "postprocessing_"
    method = config.get(f"{stage}_filter", "none")
    if method not in PREPROCESSING_FILTERS:
        raise ValueError(f"{stage}_filter must be one of {PREPROCESSING_FILTERS}.")

    def value(key):
        return config.get(prefix + key, DEFAULTS[prefix + key])

    settings = {"method": method}
    if method == "clahe":
        settings.update(
            clip_limit=_positive(value("clahe_clip_limit"), prefix + "clahe_clip_limit"),
            grid_size=_integer(value("clahe_grid_size"), prefix + "clahe_grid_size"),
        )
    elif method == "median":
        settings["kernel_size"] = _integer(
            value("median_kernel_size"), prefix + "median_kernel_size", minimum=3, odd=True,
        )
    elif method == "gamma":
        settings["gamma"] = _positive(value("gamma"), prefix + "gamma")
    elif method == "logarithmic":
        settings["coefficient"] = _positive(value("logarithmic_coefficient"), prefix + "logarithmic_coefficient")
    elif method in {"average", "gaussian"}:
        radius = _integer(value("filter_radius"), prefix + "filter_radius")
        if radius > 10:
            raise ValueError(f"{prefix}filter_radius must be at most 10.")
        settings["radius"] = radius
        if method == "gaussian":
            settings["sigma"] = _positive(value("gaussian_sigma"), prefix + "gaussian_sigma")
    elif method in {"erosion", "dilation", "opening", "closing"}:
        settings["kernel_size"] = _integer(value("morphology_kernel_size"), prefix + "morphology_kernel_size", odd=True)
    return settings


def preprocessing_settings(config):
    enabled = config.get("image_preprocessing_enabled")
    if enabled is not None:
        if not isinstance(enabled, bool):
            raise ValueError("image_preprocessing_enabled must be boolean.")
        steps = validate_preprocessing_steps(config.get("image_preprocessing_steps", []))
        return {"method": "chain", "steps": [step for step in steps if step["amount"] > 0]} if enabled else {"method": "none"}
    return processing_settings(config, "preprocessing")


PARAMETER_KEYS = {
    "clahe": {"clip_limit": "clahe_clip_limit", "grid_size": "clahe_grid_size"},
    "median": {"kernel_size": "median_kernel_size"}, "gamma": {"gamma": "gamma"},
    "logarithmic": {"coefficient": "logarithmic_coefficient"},
    "average": {"radius": "filter_radius"},
    "gaussian": {"radius": "filter_radius", "sigma": "gaussian_sigma"},
    **{name: {"kernel_size": "morphology_kernel_size"} for name in ("erosion", "dilation", "opening", "closing")},
}


def step_config(step):
    config = {"preprocessing_filter": step["algorithm"]}
    for key, value in step.get("parameters", {}).items():
        config[PARAMETER_KEYS[step["algorithm"]][key]] = value
    return config


def validate_preprocessing_steps(steps):
    if not isinstance(steps, list):
        raise ValueError("image_preprocessing_steps must be a list.")
    result, seen = [], set()
    for step in steps:
        if not isinstance(step, dict):
            raise ValueError("Each image preprocessing step must be an object.")
        algorithm = step.get("algorithm")
        if algorithm not in PREPROCESSING_FILTERS[1:] or algorithm in seen:
            raise ValueError("Image preprocessing algorithms must be known and occur only once.")
        seen.add(algorithm)
        amount = step.get("amount", 0)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount) or not 0 <= amount <= 100:
            raise ValueError("Image preprocessing amount must be from 0 to 100 percent.")
        parameters = step.get("parameters", {})
        if not isinstance(parameters, dict) or set(parameters) - set(PARAMETER_KEYS.get(algorithm, {})):
            raise ValueError(f"Unknown image preprocessing parameters for {algorithm}.")
        settings = processing_settings(step_config(dict(algorithm=algorithm, parameters=parameters)))
        result.append(dict(algorithm=algorithm, amount=float(amount),
                           parameters={key: value for key, value in settings.items() if key != "method"}))
    return result


def preprocessing_definition(config):
    """Editable steps, including zero amounts; old single filters are migrated on edit."""
    if config.get("image_preprocessing_enabled") is not None:
        return validate_preprocessing_steps(config.get("image_preprocessing_steps", []))
    settings = processing_settings(config)
    if settings["method"] == "none":
        return []
    return [dict(algorithm=settings["method"], amount=100.0,
                 parameters={key: value for key, value in settings.items() if key != "method"})]


def preprocessing_snapshot(config):
    settings = preprocessing_settings(config)
    if settings["method"] == "chain":
        enabled, steps = True, settings["steps"]
    elif settings["method"] == "none":
        enabled, steps = False, []
    else:
        enabled, steps = True, preprocessing_definition(config)
    return dict(schema_version=1, enabled=enabled, steps=deepcopy(steps))


def diagnostics_settings(config, stage):
    result = {}
    for key in ("save_histogram", "save_feature_points"):
        value = config.get(f"{stage}_{key}", False)
        if not isinstance(value, bool):
            raise ValueError(f"{stage}_{key} must be boolean.")
        result[key] = value
    result["feature_threshold"] = _integer(config.get(f"{stage}_feature_threshold", 40), f"{stage}_feature_threshold", minimum=0)
    result["limit"] = _integer(config.get(f"{stage}_diagnostics_limit", 4), f"{stage}_diagnostics_limit", minimum=0)
    return result


def postprocessing_settings(config):
    method = config.get("threshold_method", "fixed")
    if method not in {"fixed", "otsu"}:
        raise ValueError("threshold_method must be 'fixed' or 'otsu'.")
    result = {"threshold_method": method}
    for key in ("morphology_opening_size", "morphology_closing_size"):
        result[key] = _integer(config.get(key, 0), key, minimum=0, odd=True)
    fill = config.get("fill_holes", False)
    if not isinstance(fill, bool):
        raise ValueError("fill_holes must be boolean.")
    result["fill_holes"] = fill
    return result


def uses_otsu(config, postprocessor_name):
    return (
        postprocessor_name in CLASSICAL_POSTPROCESSORS
        and config.get("threshold_method", "fixed") == "otsu"
    )


def apply_classical_processing_defaults(config, source_config=None):
    for key, value in DEFAULTS.items():
        if source_config is not None and key not in source_config:
            config[key] = deepcopy(value)
        else:
            config.setdefault(key, deepcopy(value))
    preprocessing_settings(config)
    processing_settings(config, "postprocessing")
    postprocessing_settings(config)
    diagnostics_settings(config, "preprocessing")
    diagnostics_settings(config, "postprocessing")
    return config


def processing_config_fields(config, stage):
    """GUI parameter fields for the selected algorithm and optional diagnostics."""
    method = config.get(f"{stage}_filter", "none")
    prefix = "" if stage == "preprocessing" else "postprocessing_"
    parameters = {
        "clahe": ("clahe_clip_limit", "clahe_grid_size"),
        "median": ("median_kernel_size",), "gamma": ("gamma",),
        "logarithmic": ("logarithmic_coefficient",),
        "average": ("filter_radius",), "gaussian": ("filter_radius", "gaussian_sigma"),
        **{name: ("morphology_kernel_size",) for name in ("erosion", "dilation", "opening", "closing")},
    }
    descriptions = {
        "clahe_clip_limit": ("CLAHE clip limit", "float", 0.000001, 256, 1),
        "clahe_grid_size": ("CLAHE grid cells per dimension", "integer", 1, 256, 1),
        "median_kernel_size": ("Median kernel size", "integer", 3, 31, 2),
        "gamma": ("Gamma exponent", "float", 0.000001, 1000, 1),
        "logarithmic_coefficient": ("Logarithmic coefficient", "float", 0.000001, 100000, 1),
        "filter_radius": ("Filter radius (pixels)", "integer", 1, 10, 1),
        "gaussian_sigma": ("Gaussian sigma", "float", 0.000001, 1000, 1),
        "morphology_kernel_size": ("Morphology kernel size", "integer", 1, 31, 2),
    }
    fields = []
    for name in parameters.get(method, ()):
        label, kind, low, high, step = descriptions[name]
        key = prefix + name
        fields.append(dict(key=key, label=label, value_type=kind, minimum=low, maximum=high,
                           step=step, default=DEFAULTS[key], align_editor_left=True))
    for name, label in (("save_histogram", "Save histogram"), ("save_feature_points", "Save feature points")):
        fields.append(dict(key=f"{stage}_{name}", label=label, value_type="boolean", default=False,
                           description="Analysis output; does not modify the model input or prediction"))
    if config.get(f"{stage}_save_feature_points", False):
        fields.append(dict(key=f"{stage}_feature_threshold", label="Feature gradient threshold (0-255 scale)",
                           value_type="integer", minimum=0, maximum=100000, default=40, align_editor_left=True))
    if config.get(f"{stage}_save_histogram", False) or config.get(f"{stage}_save_feature_points", False):
        fields.append(dict(key=f"{stage}_diagnostics_limit", label="Analysis image limit (0 = disabled)",
                           value_type="integer", minimum=0, maximum=100000, default=4, align_editor_left=True))
    return fields
