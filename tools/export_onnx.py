"""Export any saved run that contains model weights and a configuration."""

import argparse
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def main():
    # The GUI consumes UTF-8 and the exporter may print non-ASCII diagnostics.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", help="Saved run ID or path containing checkpoint.pth and config.json.")
    parser.add_argument("--output-dir", help="New directory; existing directories are never overwritten.")
    parser.add_argument("--input-size", type=int, help="Fixed square input size; defaults to saved tile_size.")
    parser.add_argument("--opset", type=int, default=18)
    parser.add_argument("--rtol", type=float, default=1e-3)
    parser.add_argument("--atol", type=float, default=1e-3)
    parser.add_argument("--verification-image", help="Additional RGB parity check; resized to the export input size.")
    args = parser.parse_args()
    import torch
    torch.set_num_threads(min(4, torch.get_num_threads()))
    from pipeline.export.onnx_model import export_onnx_run
    try:
        output = export_onnx_run(**vars(args))
    except Exception as error:
        parser.exit(1, f"ONNX export failed: {error}\n")
    print(f"Exported ONNX: {output}", flush=True)


if __name__ == "__main__":
    main()
