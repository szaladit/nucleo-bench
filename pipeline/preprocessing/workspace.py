"""One disposable filtered dataset, held exclusively until its run finishes."""

import json
import os
from pathlib import Path
import shutil

from pipeline.image_processing.settings import preprocessing_snapshot


def save_processing_snapshot(config, output_paths):
    root = output_paths.get("run_dir")
    if root is None and output_paths.get("checkpoint"):
        root = str(Path(output_paths["checkpoint"]).parent)
    if root is not None:
        path = Path(root) / "image_processing.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(preprocessing_snapshot(config), indent=2) + "\n", encoding="utf-8")


class FilteredDatasetWorkspace:
    def __init__(self, base_root):
        self.base = Path(base_root).absolute()
        self.root = self.base / "filtered_dataset"
        self._lock = None

    def acquire(self):
        self.base.mkdir(parents=True, exist_ok=True)
        self._lock = (self.base / ".filtered_dataset.lock").open("a+b")
        if self._lock.tell() == 0:
            self._lock.write(b"0")
            self._lock.flush()
        self._lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self._lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            self._lock.close()
            self._lock = None
            raise RuntimeError("The filtered dataset is in use by another run. Wait for it to finish.") from error

    def reset(self):
        if self._lock is None:
            raise RuntimeError("Acquire the filtered dataset before resetting it.")
        # Refuse links/junctions before any recursive deletion. Only this named
        # child of the configured preprocessing root is disposable.
        target = self.root
        if target.resolve().parent != self.base.resolve() or target.name != "filtered_dataset":
            raise ValueError("Invalid filtered dataset workspace path.")
        for parent, directories, files in os.walk(target, followlinks=False):
            for name in [".", *directories, *files]:
                path = Path(parent) / name
                if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
                    raise ValueError("The filtered dataset must not contain links or junctions.")
        if target.is_symlink() or (hasattr(target, "is_junction") and target.is_junction()):
            raise ValueError("The filtered dataset must not be a link or junction.")
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True)

    def close(self):
        if self._lock is None:
            return
        try:
            self._lock.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self._lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._lock.fileno(), fcntl.LOCK_UN)
        finally:
            self._lock.close()
            self._lock = None
