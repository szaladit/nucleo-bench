"""Export model-native forward outputs, without changing the inference contract."""

import hashlib
import importlib
import json
from pathlib import Path
import tempfile
from datetime import datetime

import numpy as np
import torch

from config.sys_config import CHECKPOINT_FILENAME, CONFIG_SNAPSHOT_FILENAME, EXPORTED_RUNS_ROOT
from models.model_factory import create_model, get_model_definition
from pipeline.training.trainer import load_checkpoint
from usecases.predict import load_run_config, resolve_run_dir, resolve_threshold
from pipeline.export.onnx_metadata import EXPORT_METADATA_KEY, embed_export_metadata


OUTPUT_MEANINGS = {
    "nuclei_logits": "Foreground logits; apply sigmoid in the model decoder.",
    "distance_logits": "Model-native distance head; see distance_unet decoder.",
    "radial_distances": "StarDist radial distances; clamp nonnegative and construct polygons with NMS.",
    "hover_map": "Model-native horizontal/vertical maps; requires the selected HV postprocessor.",
    "flow_map": "Cellpose Y/X flow vectors; requires flow dynamics postprocessing.",
    "nuclei_type_logits": "Per-pixel type logits; softmax across channels, not instance IDs.",
    "cellvit_binary_logits": "CellViT background/foreground class logits.",
    "nuclei_class_logits": "HoVer-Net background/foreground class logits.",
    "tissue_logits": "Image-level tissue class logits.",
    "style_vector": "Cellpose image style embedding.",
}


def default_export_directory():
    root = Path(EXPORTED_RUNS_ROOT)
    if not root.is_absolute():
        root = Path(__file__).resolve().parents[2] / root
    now = datetime.now()
    target = root / f"{now:%Y%m%d_%H%M%S}_ONNX"
    if target.exists():
        target = root / f"{now:%Y%m%d_%H%M%S_%f}_ONNX"
    return target.resolve()


class NativeOutputWrapper(torch.nn.Module):
    def __init__(self, model, output_names):
        super().__init__()
        self.model = model
        self.output_names = tuple(output_names)

    def forward(self, image):
        outputs = self.model(image)
        if isinstance(outputs, dict):
            return tuple(outputs[name] for name in self.output_names)
        return (outputs,)


def require_onnx_dependencies():
    missing = []
    for name in ("onnx", "onnxruntime", "onnxscript"):
        try:
            importlib.import_module(name)
        except ImportError:
            missing.append(name)
    if missing:
        raise RuntimeError(
            f"Missing ONNX dependencies: {', '.join(missing)}. "
            "Install with: python -m pip install -r tools/setup/requirements-onnx.txt"
        )


def inspect_export_source(run):
    """Only saved configuration and weights make a run exportable."""
    run_dir = resolve_run_dir(run).resolve()
    for filename in (CONFIG_SNAPSHOT_FILENAME, CHECKPOINT_FILENAME):
        if not (run_dir / filename).is_file():
            raise FileNotFoundError(f"Run cannot be exported: missing {run_dir / filename}")
    saved = json.loads((run_dir / CONFIG_SNAPSHOT_FILENAME).read_text(encoding="utf-8"))
    if not isinstance(saved, dict) or not saved.get("model"):
        raise ValueError("Saved config.json must contain the model name.")
    get_model_definition(saved)
    return run_dir


def resolve_input_shape(config):
    size = config.get("tile_size")
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise ValueError("Saved config.json must contain a positive integer tile_size for ONNX export.")
    channels = int(config["in_channels"])
    name = config["model"].lower()
    if name == "hovernet":
        required = 270 if config["hovernet_mode"] == "original" else 256
        if size != required:
            raise ValueError(f"HoVer-Net {config['hovernet_mode']} requires input size {required}.")
    else:
        factor = (
            16 if name in {"cellvit", "cellpose"}
            else 2 ** int(config["depth"]) if name == "stardist"
            else 4
        )
        if size % factor:
            raise ValueError(f"{name} input size must be divisible by {factor}.")
    return (1, channels, size, size)


def load_export_config(run_dir):
    """Export geometry must come from the run, never today's user defaults."""
    saved = json.loads((Path(run_dir) / CONFIG_SNAPSHOT_FILENAME).read_text(encoding="utf-8"))
    if not isinstance(saved, dict) or "tile_size" not in saved:
        raise ValueError("Saved config.json is missing tile_size; the training input size cannot be determined.")
    config = load_run_config(Path(run_dir))
    config["tile_size"] = saved["tile_size"]
    resolve_input_shape(config)
    return config


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_outputs(session, wrapper, inputs, names, rtol, atol):
    """Fail closed: every native output must be finite and numerically close."""
    checks = []
    for label, sample in inputs:
        with torch.inference_mode():
            reference = [value.cpu().numpy() for value in wrapper(sample)]
        actual = session.run(names, {"image": sample.numpy()})
        output_checks = []
        for name, expected, observed in zip(names, reference, actual, strict=True):
            if expected.shape != observed.shape:
                raise ValueError(f"ONNX verification failed: shape mismatch for {name}.")
            if not np.isfinite(expected).all() or not np.isfinite(observed).all():
                raise ValueError(f"ONNX verification failed: non-finite output {name}.")
            difference = np.abs(expected - observed)
            if not np.allclose(expected, observed, rtol=rtol, atol=atol):
                raise ValueError(
                    f"ONNX verification failed for {name} on {label}: "
                    f"max absolute error {float(difference.max()):.6g}."
                )
            output_checks.append({
                "name": name, "shape": list(expected.shape),
                "max_absolute_error": float(difference.max()),
                "mean_absolute_error": float(difference.mean()),
            })
        checks.append({"input": label, "outputs": output_checks})
    return checks


def export_onnx_run(run, output_dir=None, opset=18,
                    rtol=1e-3, atol=1e-3, verification_image=None):
    """Publish a new export directory only after ONNX Runtime verification passes.

    Fixed batch=1 and spatial size are intentional. No decoder, tiling, instance
    postprocessor or PNG writer is included in the ONNX graph.
    """
    run_dir = inspect_export_source(run)
    if not np.isfinite([rtol, atol]).all() or rtol < 0 or atol < 0:
        raise ValueError("Verification tolerances must be finite and nonnegative.")
    if opset < 18:
        raise ValueError("The ONNX exporter requires opset 18 or newer.")
    require_onnx_dependencies()
    import onnx
    import onnxruntime as ort

    config = load_export_config(run_dir)
    shape = resolve_input_shape(config)
    checkpoint = run_dir / CHECKPOINT_FILENAME
    checkpoint_hash = _sha256(checkpoint)
    model = create_model(config).cpu()
    epoch = load_checkpoint(model, checkpoint, torch.device("cpu"))
    model.eval()
    generator = torch.Generator().manual_seed(2026)
    samples = [
        ("synthetic_uniform_seed_2026", torch.rand(shape, generator=generator)),
        ("synthetic_constant_0.5", torch.full(shape, 0.5)),
    ]
    if verification_image:
        from PIL import Image
        if shape[1] != 3:
            raise ValueError("Image verification requires a three-channel RGB model.")
        with Image.open(verification_image) as im:
            resized = im.convert("RGB").resize((shape[3], shape[2]), Image.Resampling.BILINEAR)
            image = np.asarray(resized, dtype=np.float32).transpose(2, 0, 1) / 255.0
        samples.append((f"RGB image resized to export input: {Path(verification_image).resolve()}",
                        torch.from_numpy(np.ascontiguousarray(image[None]))))
    with torch.inference_mode():
        outputs = model(samples[0][1])
    if isinstance(outputs, dict):
        names = list(outputs)
        if not names or any(not isinstance(value, torch.Tensor) for value in outputs.values()):
            raise ValueError("Model must return named tensor outputs.")
    elif isinstance(outputs, torch.Tensor):
        names = ["nuclei_logits"]
    else:
        raise ValueError("Unsupported model output; expected a tensor or a dictionary of tensors.")
    wrapper = NativeOutputWrapper(model, names).eval()
    print(f"Exporting {config['model']} from {run_dir.name}; input {shape}", flush=True)

    if output_dir is None:
        target = default_export_directory()
    else:
        target = Path(output_dir).resolve()
    if target.exists():
        raise FileExistsError(f"Export destination already exists: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".onnx-export-", dir=target.parent) as staging:
        staging = Path(staging)
        path = staging / "model.onnx"
        print("Writing model-native ONNX graph...", flush=True)
        torch.onnx.export(
            wrapper, (samples[0][1],), str(path), input_names=["image"],
            output_names=names, opset_version=opset, dynamo=True,
            external_data=False, verbose=False,
        )
        print("Checking ONNX graph and comparing CPU outputs...", flush=True)
        onnx.checker.check_model(str(path), full_check=True)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        session = ort.InferenceSession(str(path), sess_options=options,
                                       providers=["CPUExecutionProvider"])
        if [value.name for value in session.get_outputs()] != names:
            raise ValueError("Exported output names do not match the model's output contract.")
        checks = verify_outputs(session, wrapper, samples, names, rtol, atol)
        print(f"Raw-output verification passed on {len(samples)} inputs: {', '.join(names)}", flush=True)
        definition = get_model_definition(config)
        from pipeline.image_processing.settings import preprocessing_settings, processing_settings

        image_filter = preprocessing_settings(config)
        metadata = {
            "schema_version": 2, "model": definition.name, "source_run": str(run_dir),
            "checkpoint_sha256": checkpoint_hash, "checkpoint_epoch": epoch,
            "opset": opset,
            "versions": {"torch": torch.__version__, "onnx": onnx.__version__,
                         "onnxruntime": ort.__version__},
            "input": {"name": "image", "dtype": "float32", "layout": "NCHW",
                      "shape": list(shape), "dynamic_dimensions": False,
                      "preprocessing": "Full RGB image filter -> tiling -> float32 / 255 -> CHW -> batch dimension",
                      "image_filter": image_filter},
            "outputs": [{"name": value.name, "type": value.type, "shape": value.shape,
                         "meaning": OUTPUT_MEANINGS.get(value.name, "Model-native tensor.")}
                        for value in session.get_outputs()],
            "decoder": definition.decoder_name, "postprocessing": config["postprocessing"],
            "probability_map_filter": processing_settings(config, "postprocessing"),
            "prediction_threshold": resolve_threshold(run_dir, None),
            "effective_config": config,
            "graph_scope": "Native forward outputs only; no instance mask or object count.",
            "verification": {"status": "passed", "provider": "CPUExecutionProvider",
                             "rtol": rtol, "atol": atol, "checks": checks,
                             "scope": "Raw tensor parity; not segmentation accuracy or final-mask equivalence."},
        }
        # Detect a training job changing the checkpoint while export is in progress.
        if _sha256(checkpoint) != checkpoint_hash:
            raise ValueError("Source checkpoint changed during export. Retry after training finishes.")
        del session
        print("Embedding configuration and verification metadata in model.onnx...", flush=True)
        exported = onnx.load_model(str(path), load_external_data=False)
        metadata["graph_sha256"] = hashlib.sha256(exported.graph.SerializeToString()).hexdigest()
        description = (
            f"NucleoBench ONNX export. Model: {definition.display_name}. Source: {run_dir.name}.\n"
            f"Fixed batch=1; patch size {shape[2]} x {shape[3]} inherited from training. "
            "Input: NCHW float32, RGB divided by 255.\n"
            f"Apply the configured image filter to full RGB images before tiling: {image_filter}. "
            "Image filtering is external to this graph.\n"
            f"After decoding, apply the scalar-map filter {processing_settings(config, 'postprocessing')} "
            "before instance reconstruction; this step is also external.\n"
            f"Configuration, input/output descriptions and verification are in metadata_props['{EXPORT_METADATA_KEY}'].\n"
            f"Native tensor outputs require the {definition.decoder_name} decoder and "
            f"{config['postprocessing']} postprocessing; tiling and mask writing are external.\n"
            "Raw-output verification is not segmentation accuracy or final-mask equivalence."
        )
        embed_export_metadata(exported, metadata, description)
        onnx.save_model(exported, str(path), save_as_external_data=False)
        del exported
        onnx.checker.check_model(str(path), full_check=True)
        # Verify the actual single-file artifact that will be published, including metadata.
        session = ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])
        embedded = session.get_modelmeta().custom_metadata_map.get(EXPORT_METADATA_KEY)
        if embedded is None or json.loads(embedded) != json.loads(json.dumps(metadata, default=str)):
            raise ValueError("Exported ONNX metadata did not roundtrip.")
        verify_outputs(session, wrapper, samples, names, rtol, atol)
        del session
        if {item.name for item in staging.iterdir()} != {"model.onnx"}:
            raise ValueError("Single-file ONNX export produced unexpected companion files.")
        # Rename on the same filesystem; never replace a previous export.
        staging.rename(target)
    return target
