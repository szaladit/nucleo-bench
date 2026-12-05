import json
import os
from pathlib import Path

from PySide6.QtCore import Property, QUrl, QObject, Signal, Slot

from config.sys_config import CONFIG_SNAPSHOT_FILENAME, RUNS_ROOT, SUMMARY_FILENAME
from pipeline.image_processing.settings import uses_otsu
from pipeline.postprocessing.postprocessor import resolve_postprocessing_name


ROOT_DIR = Path(__file__).resolve().parents[2]
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}


class RunEvaluationController(QObject):
    stateChanged = Signal()

    def __init__(self, runs_root=RUNS_ROOT, parent=None):
        super().__init__(parent)
        root = Path(runs_root)
        self._runs_root = root.resolve() if root.is_absolute() else (ROOT_DIR / root).resolve()
        self._run_path = ""
        self._title = ""
        self._overview = {}
        self._semantic_metrics = []
        self._instance_metrics = []
        self._detection_metrics = []
        self._plot_images = []
        self._visual_images = []
        self._error_message = ""

    @Property(bool, notify=stateChanged)
    def isOpen(self):
        return bool(self._run_path)

    @Property(str, notify=stateChanged)
    def runPath(self):
        return self._run_path

    @Property(str, notify=stateChanged)
    def title(self):
        return self._title

    @Property("QVariantMap", notify=stateChanged)
    def overview(self):
        return self._overview

    @Property("QVariantList", notify=stateChanged)
    def semanticMetrics(self):
        return self._semantic_metrics

    @Property("QVariantList", notify=stateChanged)
    def instanceMetrics(self):
        return self._instance_metrics

    @Property("QVariantList", notify=stateChanged)
    def detectionMetrics(self):
        return self._detection_metrics

    @Property("QVariantList", notify=stateChanged)
    def plotImages(self):
        return self._plot_images

    @Property("QVariantList", notify=stateChanged)
    def visualImages(self):
        return self._visual_images

    @Property(str, notify=stateChanged)
    def errorMessage(self):
        return self._error_message

    def _validated_run(self, value):
        path = Path(value)
        resolved = path.resolve(strict=True)
        if resolved.parent != self._runs_root or not resolved.is_dir() or path.is_symlink():
            raise ValueError(f"Invalid run directory: {path}")
        return resolved

    @staticmethod
    def _read_json(path):
        if not path.is_file():
            return {}
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}

    @staticmethod
    def _format_number(value, digits=4):
        try:
            number = float(value)
        except (TypeError, ValueError):
            return "—"
        if number.is_integer() and abs(number) >= 1:
            return str(int(number))
        return f"{number:.{digits}f}"

    @classmethod
    def _metric_items(cls, summary, definitions):
        return [
            {
                "label": label,
                "value": cls._format_number(summary.get(key)),
            }
            for label, key in definitions
            if key in summary
        ]

    @staticmethod
    def _images(directory):
        if not directory.is_dir():
            return []
        items = []
        for path in sorted(directory.rglob("*"), key=lambda item: item.name.lower()):
            if not path.is_file() or path.is_symlink() or path.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            items.append({
                "name": path.relative_to(directory).as_posix(),
                "path": os.path.normpath(str(path.resolve())),
                "url": QUrl.fromLocalFile(str(path.resolve())).toString(),
            })
        return items

    @Slot(str, result=bool)
    def openRun(self, value):
        try:
            run = self._validated_run(value)
            summary = self._read_json(run / SUMMARY_FILENAME)
            config = self._read_json(run / CONFIG_SNAPSHOT_FILENAME)
        except (OSError, ValueError, json.JSONDecodeError) as error:
            self._error_message = str(error)
            self.stateChanged.emit()
            return False

        self._run_path = os.path.normpath(str(run))
        self._title = run.name
        self._overview = {
            "Model": summary.get("model", config.get("model", "—")),
            "Training dataset": config.get("train_dataset", "—"),
            "Evaluation dataset": config.get("eval_dataset", "—"),
            "Split strategy": config.get("split_strategy", "—"),
            "Epochs": str(config.get("epochs", "—")),
            "Batches per epoch": str(config.get("train_steps_per_epoch") or "Full dataset"),
            "Training seed": str(config.get("training_seed", "Not recorded")),
            "Image filter": config.get("preprocessing_filter", "none"),
            "Prediction map filter": config.get("postprocessing_filter", "none"),
            "Prediction threshold": "Otsu per image" if uses_otsu(config, resolve_postprocessing_name(config)) else self._format_number(
                summary.get("eval_prediction_threshold", summary.get("prediction_threshold"))
            ),
            "Mean training loss": self._format_number(summary.get("loss_mean")),
        }
        self._semantic_metrics = self._metric_items(summary, [
            ("Dice", "eval_dice_mean"),
            ("IoU", "eval_iou_mean"),
        ])
        self._instance_metrics = self._metric_items(summary, [
            ("AJI", "eval_aji_mean"),
            ("PQ", "eval_pq_mean"),
            ("SQ", "eval_sq_mean"),
            ("DQ", "eval_dq_mean"),
        ])
        self._detection_metrics = self._metric_items(summary, [
            ("True Positive", "eval_tp_mean"),
            ("False Positive", "eval_fp_mean"),
            ("False Negative", "eval_fn_mean"),
        ])
        self._plot_images = self._images(run / "plots")
        self._visual_images = self._images(run / "eval_visuals")
        self._error_message = ""
        self.stateChanged.emit()
        return True

    @Slot()
    def closeRun(self):
        self._run_path = ""
        self._title = ""
        self._overview = {}
        self._semantic_metrics = []
        self._instance_metrics = []
        self._detection_metrics = []
        self._plot_images = []
        self._visual_images = []
        self._error_message = ""
        self.stateChanged.emit()
