from copy import deepcopy
import importlib
import json
from pathlib import Path
import re
from uuid import uuid4

from PySide6.QtCore import Property, QObject, Signal, Slot, QUrl

from config.benchmark_presets import (
    BUILTIN_PRESET_ROOT,
    build_preset_config,
    load_benchmark_preset,
)
from pipeline.image_processing.settings import (
    PREPROCESSING_FILTERS, processing_config_fields, preprocessing_definition, preprocessing_snapshot,
)
from config.sys_config import (
    CONFIG_SNAPSHOT_FILENAME,
    DEFAULT_POSTPROCESSING_BY_MODEL,
    MAX_EXPERIMENT_QUEUE_SIZE,
    PROJECT_NAME,
    QUEUE_CONFIGS_ROOT,
    RUNS_ROOT,
)
from pipeline.postprocessing.postprocessor import (
    get_available_postprocessor_names,
    resolve_postprocessing_name,
)
from pipeline.tiling import get_available_tiling_strategy_names, validate_tiling_config
from models.model_factory import (
    apply_model_defaults,
    get_available_model_names,
    get_model_config_schema,
    get_model_definition,
    validate_model_config,
)
from tools.run_queue import save_run_config


PIPELINE_MODE_ORDER = ("preprocess", "train", "eval")
SAVED_PRESET_ROOT = Path(__file__).resolve().parents[2] / "config" / "saved_presets"


def _load_user_config():
    usr_config = importlib.import_module("config.usr_config")
    usr_config = importlib.reload(usr_config)
    return deepcopy(usr_config.CONFIG)


def _safe_filename(value):
    normalized = re.sub(r"[^A-Za-z0-9_-]+", "_", value.strip()).strip("_")
    return normalized or "config"


class ConfigController(QObject):
    tabsChanged = Signal()
    currentIndexChanged = Signal()
    currentConfigChanged = Signal()
    messageChanged = Signal()

    def __init__(self, parent=None, runs_root=RUNS_ROOT):
        super().__init__(parent)
        self._runs_root = Path(runs_root).resolve()
        self._tabs = []
        self._current_index = -1
        self._message = ""
        from gui.backend.image_preprocessing_controller import ImagePreprocessingController
        self._image_preprocessing_editor = ImagePreprocessingController(self)
        self._image_preprocessing_editor.applied.connect(self._apply_image_preprocessing)
        self.addTab()

    @Property(QObject, constant=True)
    def imagePreprocessingEditor(self):
        return self._image_preprocessing_editor

    @Property(bool, notify=currentConfigChanged)
    def imagePreprocessingEnabled(self):
        return preprocessing_snapshot(self.currentConfig)["enabled"]

    @Slot(bool)
    def setImagePreprocessingEnabled(self, enabled):
        tab = self._current_tab()
        if not tab or not tab["enabled"]:
            return
        steps = preprocessing_definition(tab["config"])
        tab["config"]["image_preprocessing_steps"] = steps
        tab["config"]["image_preprocessing_enabled"] = enabled
        if enabled:
            requested = tab["config"].get("mode", [])
            modes = PIPELINE_MODE_ORDER if "all" in requested else requested
            tab["config"]["mode"] = [mode for mode in PIPELINE_MODE_ORDER if mode == "preprocess" or mode in modes]
        self._refresh_preset_modified(tab)
        self._emit_tab_update()

    @Slot(result=bool)
    def editImagePreprocessing(self):
        tab = self._current_tab()
        if not tab or not tab["enabled"]:
            return False
        self._image_preprocessing_editor.open(tab["id"], tab["config"])
        return True

    @Slot(str, object)
    def _apply_image_preprocessing(self, tab_id, steps):
        tab = next((tab for tab in self._tabs if tab["id"] == tab_id), None)
        if tab is None:
            self._set_message("The edited configuration no longer exists.")
            return
        enabled = preprocessing_snapshot(tab["config"])["enabled"]
        tab["config"]["image_preprocessing_steps"] = deepcopy(steps)
        tab["config"]["image_preprocessing_enabled"] = enabled
        self._refresh_preset_modified(tab)
        self._emit_tab_update()

    def _current_tab(self):
        if 0 <= self._current_index < len(self._tabs):
            return self._tabs[self._current_index]
        return None

    @Property("QVariantList", notify=tabsChanged)
    def tabs(self):
        return [
            {
                "id": tab["id"],
                "name": tab["name"],
                "enabled": tab["enabled"],
                "presetName": tab["config"].get("_benchmark_preset", {}).get("display_name", ""),
                "presetModified": tab["config"].get("_benchmark_preset", {}).get("modified", False),
            }
            for tab in self._tabs
        ]

    @Property(int, notify=tabsChanged)
    def count(self):
        return len(self._tabs)

    @Property(int, notify=currentIndexChanged)
    def currentIndex(self):
        return self._current_index

    @Property("QVariantMap", notify=currentConfigChanged)
    def currentConfig(self):
        tab = self._current_tab()
        return deepcopy(tab["config"]) if tab else {}

    @Property(str, notify=currentConfigChanged)
    def currentName(self):
        tab = self._current_tab()
        return tab["name"] if tab else ""

    @Property(bool, notify=currentConfigChanged)
    def currentEnabled(self):
        tab = self._current_tab()
        return bool(tab and tab["enabled"])

    @Property(int, notify=tabsChanged)
    def enabledCount(self):
        return sum(tab["enabled"] for tab in self._tabs)

    @Property(int, constant=True)
    def maximumCount(self):
        return MAX_EXPERIMENT_QUEUE_SIZE

    @Property("QVariantList", constant=True)
    def availableModels(self):
        return get_available_model_names()

    @Property("QVariantList", constant=True)
    def availablePostprocessors(self):
        return get_available_postprocessor_names()

    @Property("QVariantList", constant=True)
    def availablePreprocessingFilters(self):
        return list(PREPROCESSING_FILTERS)

    @Property("QVariantList", constant=True)
    def availablePostprocessingFilters(self):
        return list(PREPROCESSING_FILTERS)

    @Property("QVariantList", notify=currentConfigChanged)
    def currentPreprocessingFields(self):
        return processing_config_fields(self.currentConfig, "preprocessing")

    @Property("QVariantList", notify=currentConfigChanged)
    def currentPostprocessingFields(self):
        return processing_config_fields(self.currentConfig, "postprocessing")

    @Property("QVariantList", constant=True)
    def availableTilingStrategies(self):
        return get_available_tiling_strategy_names()

    @Property(str, constant=True)
    def benchmarkPresetFolderUrl(self):
        return QUrl.fromLocalFile(str(BUILTIN_PRESET_ROOT)).toString()

    @Property(str, constant=True)
    def benchmarkPresetFolder(self):
        project_root = Path(__file__).resolve().parents[2]
        return BUILTIN_PRESET_ROOT.relative_to(project_root).as_posix()

    @Property(str, constant=True)
    def savedPresetFolderUrl(self):
        return QUrl.fromLocalFile(str(SAVED_PRESET_ROOT)).toString()

    @Property(str, notify=currentConfigChanged)
    def presetSaveFileUrl(self):
        path = SAVED_PRESET_ROOT / f"{_safe_filename(self.currentName)}.json"
        return QUrl.fromLocalFile(str(path)).toString()

    @Property(str, constant=True)
    def queueConfigFolder(self):
        return Path(QUEUE_CONFIGS_ROOT).as_posix()

    @Property("QVariantList", notify=currentConfigChanged)
    def currentModelFields(self):
        tab = self._current_tab()
        if not tab:
            return []
        try:
            return get_model_config_schema(tab["config"])
        except (KeyError, ValueError):
            return []

    @Property(str, notify=currentConfigChanged)
    def currentDecoderName(self):
        tab = self._current_tab()
        if not tab:
            return "Automatic decoder"
        try:
            return get_model_definition(tab["config"]).display_name + " decoder"
        except (KeyError, ValueError):
            return "Automatic decoder"

    @Property(str, notify=currentConfigChanged)
    def currentPresetName(self):
        tab = self._current_tab()
        if not tab:
            return ""
        return tab["config"].get("_benchmark_preset", {}).get("display_name", "")

    @Property(str, notify=currentConfigChanged)
    def currentPresetStatus(self):
        tab = self._current_tab()
        provenance = tab["config"].get("_benchmark_preset", {}) if tab else {}
        if not provenance:
            return ""
        return "Modified" if provenance.get("modified") else "Unmodified"

    @Property(str, notify=messageChanged)
    def message(self):
        return self._message

    def _set_message(self, message):
        if message != self._message:
            self._message = message
            self.messageChanged.emit()

    def _emit_tab_update(self):
        self.tabsChanged.emit()
        self.currentConfigChanged.emit()

    @Slot(result=bool)
    def addTab(self):
        if len(self._tabs) >= MAX_EXPERIMENT_QUEUE_SIZE:
            self._set_message(f"A maximum of {MAX_EXPERIMENT_QUEUE_SIZE} configurations is allowed.")
            return False
        source_tab = self._current_tab()
        source_config = deepcopy(source_tab["config"]) if source_tab else _load_user_config()
        self._tabs.append({
            "id": uuid4().hex[:10],
            "name": f"Config {len(self._tabs) + 1}",
            "enabled": True,
            "config": source_config,
            "preset_baseline": deepcopy(source_tab.get("preset_baseline")) if source_tab else None,
        })
        self._current_index = len(self._tabs) - 1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("")
        return True

    @Slot(int)
    def selectTab(self, index):
        if not 0 <= index < len(self._tabs) or index == self._current_index:
            return
        self._current_index = index
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()

    @Slot(int)
    def closeTab(self, index):
        if not 0 <= index < len(self._tabs):
            return
        self._tabs.pop(index)
        if not self._tabs:
            self._current_index = -1
        elif self._current_index >= len(self._tabs):
            self._current_index = len(self._tabs) - 1
        elif index < self._current_index:
            self._current_index -= 1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()

    @Slot()
    def clearTabs(self):
        if not self._tabs:
            return
        self._tabs = []
        self._current_index = -1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("All Train & Eval configurations were removed.")

    @Slot(int, int, result=bool)
    def moveTab(self, from_index, to_index):
        if (
            not 0 <= from_index < len(self._tabs)
            or not 0 <= to_index < len(self._tabs)
            or from_index == to_index
        ):
            return False

        tab = self._tabs.pop(from_index)
        self._tabs.insert(to_index, tab)
        if self._current_index == from_index:
            self._current_index = to_index
        elif from_index < self._current_index <= to_index:
            self._current_index -= 1
        elif to_index <= self._current_index < from_index:
            self._current_index += 1

        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("")
        return True

    @Slot(str)
    def setCurrentName(self, name):
        tab = self._current_tab()
        normalized = name.strip()
        if not tab or not normalized or normalized == tab["name"]:
            return
        tab["name"] = normalized
        self._emit_tab_update()

    @Slot(bool)
    def setCurrentEnabled(self, enabled):
        tab = self._current_tab()
        if not tab or tab["enabled"] == bool(enabled):
            return
        tab["enabled"] = bool(enabled)
        self._emit_tab_update()

    def _set_value(self, key, value):
        tab = self._current_tab()
        if not tab or not tab["enabled"] or key not in tab["config"]:
            return
        if tab["config"][key] != value:
            tab["config"][key] = value
            if key == "model":
                apply_model_defaults(tab["config"])
                tab["config"]["postprocessing"] = DEFAULT_POSTPROCESSING_BY_MODEL.get(
                    str(value).lower(), "connected_components"
                )
                if str(value).lower() != "hovernet":
                    tab["config"]["tiling_strategy"] = "overlap_average"
                    tab["config"]["tile_output_size"] = int(tab["config"]["tile_size"])
                    tab["config"]["tile_padding_mode"] = "constant"
            if (
                key == "tile_size"
                and tab["config"].get("tiling_strategy", "overlap_average")
                == "overlap_average"
            ):
                tab["config"]["tile_output_size"] = int(value)
            if key == "tiling_strategy":
                if value == "overlap_average":
                    tab["config"]["tile_output_size"] = int(tab["config"]["tile_size"])
                    tab["config"]["tile_padding_mode"] = "constant"
                elif value == "center_valid":
                    tab["config"]["tile_padding_mode"] = "reflect"
            if (
                key in {"model", "hovernet_mode"}
                and str(tab["config"].get("model", "")).lower() == "hovernet"
            ):
                mode = str(tab["config"].get("hovernet_mode", "fast")).lower()
                tile_size, output_size = (270, 80) if mode == "original" else (256, 164)
                tab["config"]["use_tiling"] = True
                tab["config"]["tiling_strategy"] = "center_valid"
                tab["config"]["tile_size"] = tile_size
                tab["config"]["tile_stride"] = min(
                    int(tab["config"].get("tile_stride", output_size)),
                    output_size,
                )
                tab["config"]["tile_output_size"] = output_size
                tab["config"]["tile_padding_mode"] = "reflect"
            self._refresh_preset_modified(tab)
            self.tabsChanged.emit()
            self.currentConfigChanged.emit()

    @staticmethod
    def _comparable_config(config):
        return {key: value for key, value in config.items() if key != "_benchmark_preset"}

    def _refresh_preset_modified(self, tab):
        provenance = tab["config"].get("_benchmark_preset")
        baseline = tab.get("preset_baseline")
        if not provenance or baseline is None:
            return
        provenance["modified"] = (
            self._comparable_config(tab["config"]) != self._comparable_config(baseline)
        )

    @Slot(str, str)
    def setStringValue(self, key, value):
        self._set_value(key, str(value))

    @Slot(str, int)
    def setIntValue(self, key, value):
        self._set_value(key, int(value))

    @Slot(str, float)
    def setFloatValue(self, key, value):
        self._set_value(key, float(value))

    @Slot(str, bool)
    def setBoolValue(self, key, value):
        self._set_value(key, bool(value))

    @Slot(str, str)
    def setStringListValue(self, key, csv_value):
        values = [value.strip() for value in csv_value.split(",") if value.strip()]
        self._set_value(key, values)

    @Slot(str, str)
    def setIntListValue(self, key, csv_value):
        try:
            values = [int(value.strip()) for value in csv_value.split(",") if value.strip()]
        except ValueError:
            self._set_message(f"Invalid integer list for {key}.")
            return
        self._set_value(key, values)
        self._set_message("")

    @Slot(str, bool)
    def setModeEnabled(self, mode, enabled):
        tab = self._current_tab()
        if not tab or not tab["enabled"] or mode not in PIPELINE_MODE_ORDER:
            return
        if mode == "preprocess" and not enabled and tab["config"].get("image_preprocessing_enabled") is True:
            self._set_message("Image Preprocessing requires the preprocessing stage.")
            self.currentConfigChanged.emit()
            return
        current_modes = tab["config"].get("mode", ["all"])
        modes = set(PIPELINE_MODE_ORDER if "all" in current_modes else current_modes)
        if enabled:
            modes.add(mode)
        else:
            modes.discard(mode)
        if not modes:
            self._set_message("At least one pipeline stage must remain enabled.")
            self.currentConfigChanged.emit()
            return
        tab["config"]["mode"] = [item for item in PIPELINE_MODE_ORDER if item in modes]
        self._refresh_preset_modified(tab)
        self.tabsChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("")

    @Slot()
    def resetCurrentFromUserConfig(self):
        tab = self._current_tab()
        if not tab or not tab["enabled"]:
            return
        tab["config"] = _load_user_config()
        tab["preset_baseline"] = None
        self.tabsChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("Default configuration applied to the selected tab.")

    @staticmethod
    def _local_path(value):
        url = QUrl(value)
        if url.isLocalFile():
            return Path(url.toLocalFile())
        return Path(value)

    def _load_presets(self, presets):
        if len(self._tabs) + len(presets) > MAX_EXPERIMENT_QUEUE_SIZE:
            available = MAX_EXPERIMENT_QUEUE_SIZE - len(self._tabs)
            raise ValueError(
                f"Selected {len(presets)} presets, but only {available} "
                "Train & Eval tab slot(s) are available."
            )
        base_config = _load_user_config()
        for preset in presets:
            config = build_preset_config(preset, base_config)
            self._tabs.append({
                "id": uuid4().hex[:10],
                "name": preset.display_name.removeprefix(f"{PROJECT_NAME} "),
                "enabled": True,
                "config": config,
                "preset_baseline": deepcopy(config),
            })
        self._current_index = len(self._tabs) - 1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("")

    @Slot("QVariantList", result=bool)
    def loadPresetFiles(self, file_paths):
        file_paths = list(file_paths or [])
        if not file_paths:
            self._set_message("Select at least one benchmark preset.")
            return False
        try:
            presets = [
                load_benchmark_preset(self._local_path(file_path))
                for file_path in file_paths
            ]
            self._load_presets(presets)
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
            self._set_message(f"Could not load benchmark presets: {error}")
            return False
        return True

    @Slot(result=bool)
    def prepareSavedPresetFolder(self):
        try:
            SAVED_PRESET_ROOT.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            self._set_message(f"Could not open preset folder: {error}")
            return False
        return True

    @Slot(str, result=bool)
    def saveCurrentPreset(self, file_path):
        tab = self._current_tab()
        if tab is None:
            self._set_message("Select a Train & Eval configuration to save.")
            return False
        try:
            if not file_path.strip():
                raise ValueError("Select a preset filename.")
            path = self._local_path(file_path)
            if not path.suffix:
                path = path.with_suffix(".json")
            if path.suffix.lower() != ".json":
                raise ValueError("Presets must use the .json extension.")
            save_run_config(path, deepcopy(tab["config"]))
        except (OSError, ValueError, TypeError) as error:
            self._set_message(f"Could not save preset: {error}")
            return False
        self._set_message(f"Preset saved: {path.name}")
        return True

    @Slot("QVariantList", result=bool)
    def loadSavedPresetFiles(self, file_paths):
        file_paths = list(file_paths or [])
        if not file_paths:
            self._set_message("Select at least one saved preset.")
            return False
        if len(self._tabs) + len(file_paths) > MAX_EXPERIMENT_QUEUE_SIZE:
            self._set_message(f"Only {MAX_EXPERIMENT_QUEUE_SIZE - len(self._tabs)} Train & Eval tab slot(s) are available.")
            return False
        imported = []
        try:
            base_config = _load_user_config()
            for value in file_paths:
                path = self._local_path(value)
                if path.suffix.lower() != ".json":
                    raise ValueError("Presets must use the .json extension.")
                saved = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(saved, dict) or "model" not in saved:
                    raise ValueError("A saved preset must contain a Train & Eval configuration.")
                config = deepcopy(base_config)
                config.update(saved)
                apply_model_defaults(config, source_config=saved)
                config["postprocessing"] = resolve_postprocessing_name(saved)
                validate_model_config(config)
                validate_tiling_config(config)
                imported.append({
                    "id": uuid4().hex[:10], "name": path.stem, "enabled": True,
                    "config": config, "preset_baseline": None,
                })
        except (OSError, ValueError, TypeError) as error:
            self._set_message(f"Could not load saved presets: {error}")
            return False
        self._tabs.extend(imported)
        self._current_index = len(self._tabs) - 1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message("")
        return True

    @Slot("QVariantList", bool, result=bool)
    def importRunConfigs(self, run_paths, allow_overwrite=False):
        run_paths = list(run_paths or [])
        if not run_paths:
            self._set_message("Select at least one run to load.")
            return False
        if len(run_paths) > MAX_EXPERIMENT_QUEUE_SIZE:
            self._set_message(
                f"At most {MAX_EXPERIMENT_QUEUE_SIZE} run configurations can be loaded at once."
            )
            return False

        imported_tabs = []
        base_config = _load_user_config()
        try:
            for value in run_paths:
                run_path = Path(value)
                resolved_run = run_path.resolve(strict=True)
                if (
                    resolved_run.parent != self._runs_root
                    or not resolved_run.is_dir()
                    or run_path.is_symlink()
                ):
                    raise ValueError(f"Invalid run directory: {run_path}")
                config_path = resolved_run / CONFIG_SNAPSHOT_FILENAME
                with config_path.open(encoding="utf-8") as input_file:
                    saved_config = json.load(input_file)
                if not isinstance(saved_config, dict):
                    raise TypeError(f"Run config must be a JSON object: {config_path}")
                complete_config = deepcopy(base_config)
                complete_config.update(saved_config)
                apply_model_defaults(complete_config, source_config=saved_config)
                complete_config["postprocessing"] = resolve_postprocessing_name(saved_config)
                imported_tabs.append({
                    "id": uuid4().hex[:10],
                    "name": resolved_run.name,
                    "enabled": True,
                    "config": complete_config,
                    "preset_baseline": None,
                })
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
            self._set_message(f"Could not load run configuration: {error}")
            return False

        overflow = len(self._tabs) + len(imported_tabs) - MAX_EXPERIMENT_QUEUE_SIZE
        if overflow > 0 and not allow_overwrite:
            self._set_message(
                f"Loading these runs requires replacing the last {overflow} Train & Eval configuration(s)."
            )
            return False
        if overflow > len(self._tabs):
            self._set_message("The selected run configurations cannot fit in Train & Eval.")
            return False

        if overflow > 0:
            del self._tabs[-overflow:]
        self._tabs.extend(imported_tabs)
        self._current_index = len(self._tabs) - 1
        self.tabsChanged.emit()
        self.currentIndexChanged.emit()
        self.currentConfigChanged.emit()
        self._set_message(f"Loaded {len(imported_tabs)} run configuration(s).")
        return True

    def enabled_config_paths(self):
        root = Path(QUEUE_CONFIGS_ROOT)
        paths = []
        for tab in self._tabs:
            if not tab["enabled"]:
                continue
            path = root / f"{_safe_filename(tab['name'])}_{tab['id']}.json"
            save_run_config(path, deepcopy(tab["config"]))
            paths.append(str(path))
        return paths

    def enabled_run_plans(self):
        plans = []
        for tab in self._tabs:
            if not tab["enabled"]:
                continue
            configured_modes = tab["config"].get("mode", ["all"])
            modes = (
                list(PIPELINE_MODE_ORDER)
                if "all" in configured_modes
                else [mode for mode in PIPELINE_MODE_ORDER if mode in configured_modes]
            )
            plans.append({
                "id": tab["id"],
                "configuration_key": json.dumps(tab["config"], sort_keys=True),
                "name": tab["name"],
                "modes": modes,
                "epochs": max(1, int(tab["config"].get("epochs", 1))),
            })
        return plans
