"""Self-contained ONNX export metadata shared by the exporter and the browser."""

from functools import lru_cache
import json
from pathlib import Path

EXPORT_METADATA_KEY = "org.nucleobench.export"


def embed_export_metadata(model, metadata, description):
    import onnx
    properties = {entry.key: entry.value for entry in model.metadata_props}
    properties[EXPORT_METADATA_KEY] = json.dumps(metadata, ensure_ascii=False, default=str, allow_nan=False)
    onnx.helper.set_model_props(model, properties)
    model.doc_string = description


@lru_cache(maxsize=32)
def _read_metadata(path, modified, size):
    import onnx
    from google.protobuf.message import DecodeError
    try:
        model = onnx.load_model(path, load_external_data=False)
    except DecodeError as error:
        raise ValueError(f"Invalid ONNX file: {path}") from error
    values = {entry.key: entry.value for entry in model.metadata_props}
    if EXPORT_METADATA_KEY not in values:
        raise ValueError("The ONNX file has no NucleoBench export metadata.")
    details = json.loads(values[EXPORT_METADATA_KEY])
    if not isinstance(details, dict):
        raise ValueError("ONNX export metadata must be an object.")
    return details


def read_export_metadata(path):
    path = Path(path).resolve()
    stat = path.stat()
    # Cache only the small description, never network weights or a runtime session.
    return _read_metadata(str(path), stat.st_mtime_ns, stat.st_size)
