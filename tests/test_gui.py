import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import json

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QObject, QUrl, QMetaObject
from PySide6.QtGui import QGuiApplication, QTextDocument
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from gui.backend.config_controller import ConfigController
from gui.backend.compare_controller import CompareController
from gui.backend.comparison_list_model import ComparisonListModel
from gui.backend.exported_run_list_model import ExportedRunListModel
from gui.backend.diagnostics_controller import DiagnosticsController
from gui.backend.gui_controller import GuiController
from gui.backend.log_model import LogModel
from gui.backend.prediction_controller import PredictionController
from gui.backend.onnx_export_controller import OnnxExportController
from gui.backend.queue_controller import QueueController
from gui.backend.run_list_model import RunListModel
from gui.backend.run_evaluation_controller import RunEvaluationController
from gui.backend.test_controller import TestController
from gui.system_sleep import SleepPolicyGuard
from config.benchmark_presets import BUILTIN_PRESET_ROOT
from config.sys_config import MAX_EXPERIMENT_QUEUE_SIZE


ROOT_DIR = Path(__file__).resolve().parents[1]


class PowerCfgResult:
    def __init__(self, stdout="", stderr="", returncode=0):
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode


class GuiTests(unittest.TestCase):
    def test_legacy_comparison_layout_preserves_both_resource_tables(self):
        from gui.backend.comparison_report import normalize_report
        source = ('<table data-layout="two-column"><tr><td>'
                  '<h2>Training</h2><table><tr><th>Metric</th><th>Value</th></tr>'
                  '<tr><td>CPU</td><td>12.5</td></tr></table></td><td></td><td>'
                  '<h2>Evaluation</h2><table><tr><th>Metric</th><th>Value</th></tr>'
                  '<tr><td>GPU</td><td>99</td></tr></table></td></tr></table>')
        result = normalize_report(source)
        self.assertIn('## Training', result)
        self.assertIn('## Evaluation', result)
        self.assertIn('| CPU | 12.5 |', result)
        self.assertIn('| GPU | 99 |', result)
        self.assertEqual(result.count('| Metric | Value |'), 2)
        self.assertNotIn('<table', result)

    def test_comparison_heading_after_list_is_a_separate_block(self):
        source = ('# Run comparison\n\n- Baseline: `C:\\runs\\baseline`\n'
                  '- Candidate: `C:\\runs\\candidate`\n\n'
                  '<h2 style="margin-top:36px;">Run code legend</h2>\n\n'
                  '| Run | ID |\n| --- | --- |\n| Baseline | example |\n')
        document = QTextDocument()
        document.setHtml(CompareController._markdown_to_html(source))
        blocks = []
        block = document.begin()
        while block.isValid():
            blocks.append(block.text())
            block = block.next()
        self.assertIn('Candidate: C:\\runs\\candidate', blocks)
        self.assertIn('Run code legend', blocks)

    @classmethod
    def setUpClass(cls):
        QQuickStyle.setStyle("Basic")
        cls.app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])

    def test_config_tabs_keep_independent_complete_configs(self):
        controller = ConfigController()
        self.assertEqual(controller.currentConfig["postprocessing"], "watershed")
        controller.setIntValue("epochs", 3)
        self.assertTrue(controller.addTab())
        controller.setCurrentName("Long run")
        controller.setIntValue("epochs", 11)

        self.assertEqual(controller.currentConfig["epochs"], 11)
        controller.selectTab(0)
        self.assertEqual(controller.currentConfig["epochs"], 3)
        self.assertEqual(controller.count, 2)

    def test_classical_processing_settings_roundtrip_and_legacy_import(self):
        controller = ConfigController()
        self.assertTrue({"none", "clahe", "median", "negate", "gamma", "logarithmic", "grayscale",
                         "equalize", "average", "gaussian", "sobel", "laplacian"}.issubset(controller.availablePreprocessingFilters))
        self.assertEqual(controller.availablePostprocessingFilters, controller.availablePreprocessingFilters)
        controller.setStringValue("preprocessing_filter", "clahe")
        controller.setFloatValue("clahe_clip_limit", 3.0)
        controller.setStringValue("threshold_method", "otsu")
        controller.setIntValue("morphology_opening_size", 3)
        controller.setBoolValue("fill_holes", True)
        self.assertTrue(controller.addTab())
        controller.setStringValue("preprocessing_filter", "median")
        controller.selectTab(0)
        self.assertEqual(controller.currentConfig["preprocessing_filter"], "clahe")
        self.assertEqual(controller.currentConfig["clahe_clip_limit"], 3.0)
        self.assertEqual(controller.currentConfig["threshold_method"], "otsu")
        self.assertTrue(controller.currentConfig["fill_holes"])
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "old_run"
            run.mkdir()
            (run / "config.json").write_text(json.dumps({"model": "unet"}), encoding="utf-8")
            importer = ConfigController(runs_root=directory)
            with patch("gui.backend.config_controller._load_user_config", return_value=controller.currentConfig):
                self.assertTrue(importer.importRunConfigs([str(run)]))
            self.assertEqual(importer.currentConfig["preprocessing_filter"], "none")
            self.assertEqual(importer.currentConfig["threshold_method"], "fixed")
            self.assertFalse(importer.currentConfig["fill_holes"])

    def test_otsu_source_is_displayed_as_automatic_and_rejects_prediction_override(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = root / "otsu_run"
            run.mkdir()
            config = {
                "model": "unet", "eval_dataset": "consep", "preprocessing_filter": "clahe",
                "postprocessing": "connected_components", "threshold_method": "otsu",
            }
            (run / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (run / "summary.json").write_text(json.dumps({"eval_prediction_threshold": 0.5}), encoding="utf-8")
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            (root / "datasets" / "ConSep").mkdir(parents=True)
            image = root / "image.png"
            image.write_bytes(b"image")
            predictor = PredictionController(runs_root=root)
            predictor.inspectSource(str(run))
            self.assertTrue(predictor.sourceReady)
            self.assertEqual(predictor.sourceDetails["thresholdSource"], "Otsu")
            self.assertTrue(predictor.sourceDetails["automaticThreshold"])
            self.assertFalse(predictor.startPrediction(str(run), str(image), "", "0.7", "CPU", False, False))
            final_test = TestController(runs_root=root, dataset_root=root / "datasets")
            final_test.inspectSource(str(run))
            self.assertTrue(final_test.sourceReady)
            self.assertEqual(final_test.sourceDetails["threshold"], "Otsu per image")
            overview = RunEvaluationController(runs_root=root)
            self.assertTrue(overview.openRun(str(run)))
            self.assertEqual(overview.overview["Prediction threshold"], "Otsu per image")
            self.assertEqual(overview.overview["Image filter"], "clahe")

    def test_english_dialog_buttons_preserve_confirmation_actions(self):
        from PySide6.QtCore import QLocale

        previous_locale = QLocale()
        self.addCleanup(QLocale.setDefault, previous_locale)
        QLocale.setDefault(QLocale("hu_HU"))
        engine = QQmlApplicationEngine()
        engine.loadData(b'''
import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs as FileDialogs
import "components"
ApplicationWindow {
    visible: true
    width: 500
    height: 300
    property int acceptedCount: 0
    property int rejectedCount: 0
    property bool fileUsesQt: (filePicker.options & FileDialogs.FileDialog.DontUseNativeDialog) !== 0
    property bool folderUsesQt: (folderPicker.options & FileDialogs.FolderDialog.DontUseNativeDialog) !== 0
    Dialog {
        objectName: "confirmationDialog"
        title: "Delete selected runs?"
        standardButtons: Dialog.Yes | Dialog.No | Dialog.Cancel
        footer: EnglishDialogButtonBox { }
        onAccepted: acceptedCount++
        onRejected: rejectedCount++
    }
    Dialog {
        objectName: "messageDialog"
        title: "Message"
        standardButtons: Dialog.Ok
        footer: EnglishDialogButtonBox { }
        onAccepted: acceptedCount++
    }
    FileDialogs.FileDialog { id: filePicker; objectName: "nativeFileDialog" }
    FileDialogs.FolderDialog { id: folderPicker; objectName: "nativeFolderDialog" }
}
''', QUrl.fromLocalFile(str(ROOT_DIR / "gui" / "qml" / "LanguagePreview.qml")))
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        self.app.processEvents()
        dialog = window.findChild(QObject, "confirmationDialog")
        for label in ("Yes", "No", "Cancel"):
            button = window.findChild(QObject, "englishDialogButton_" + label)
            self.assertIsNotNone(button)
            self.assertEqual(button.property("text"), label)
            QMetaObject.invokeMethod(dialog, "open")
            self.app.processEvents()
            QMetaObject.invokeMethod(button, "clicked")
            self.app.processEvents()
            self.assertFalse(dialog.property("visible"))
        self.assertEqual(window.property("acceptedCount"), 1)
        self.assertEqual(window.property("rejectedCount"), 2)
        message = window.findChild(QObject, "messageDialog")
        ok_button = window.findChild(QObject, "englishDialogButton_OK")
        self.assertIsNotNone(ok_button)
        self.assertEqual(ok_button.property("text"), "OK")
        QMetaObject.invokeMethod(message, "open")
        self.app.processEvents()
        QMetaObject.invokeMethod(ok_button, "clicked")
        self.app.processEvents()
        self.assertFalse(message.property("visible"))
        self.assertEqual(window.property("acceptedCount"), 2)
        for name in ("nativeFileDialog", "nativeFolderDialog"):
            chooser = window.findChild(QObject, name)
            self.assertEqual(chooser.property("acceptLabel"), "")
            self.assertEqual(chooser.property("rejectLabel"), "")
        self.assertFalse(window.property("fileUsesQt"))
        self.assertFalse(window.property("folderUsesQt"))
        window.close()

    def test_training_schedule_and_seed_are_saved_from_preset_and_gui(self):
        from unittest.mock import patch

        controller = ConfigController()
        self.assertTrue(controller.loadPresetFiles([
            str(BUILTIN_PRESET_ROOT / "stardist_reference_aligned.json")
        ]))
        self.assertEqual(controller.currentConfig["train_steps_per_epoch"], 100)
        self.assertEqual(controller.currentConfig["training_seed"], 42)
        controller.setIntValue("train_steps_per_epoch", 12)
        controller.setIntValue("training_seed", 0)
        self.assertEqual(controller.currentPresetStatus, "Modified")
        with tempfile.TemporaryDirectory() as directory:
            with patch("gui.backend.config_controller.QUEUE_CONFIGS_ROOT", directory):
                paths = controller.enabled_config_paths()
            saved = json.loads(Path(paths[-1]).read_text())
            self.assertEqual(saved["train_steps_per_epoch"], 12)
            self.assertEqual(saved["training_seed"], 0)

    def test_hovernet_selection_applies_native_fast_geometry(self):
        controller = ConfigController()
        controller.setStringValue("model", "hovernet")

        self.assertEqual(controller.currentConfig["postprocessing"], "hovernet")
        self.assertEqual(controller.currentConfig["hovernet_mode"], "fast")
        self.assertTrue(controller.currentConfig["use_tiling"])
        self.assertEqual(controller.currentConfig["tiling_strategy"], "center_valid")
        self.assertEqual(controller.currentConfig["tile_size"], 256)
        self.assertLessEqual(controller.currentConfig["tile_stride"], 164)
        self.assertEqual(controller.currentConfig["tile_output_size"], 164)
        self.assertEqual(controller.currentConfig["tile_padding_mode"], "reflect")
        self.assertIn("hovernet", controller.availablePostprocessors)

        controller.setStringValue("model", "unet")
        self.assertEqual(controller.currentConfig["tiling_strategy"], "overlap_average")
        self.assertEqual(
            controller.currentConfig["tile_output_size"],
            controller.currentConfig["tile_size"],
        )
        self.assertEqual(controller.currentConfig["tile_padding_mode"], "constant")

    def test_cellpose_selection_exposes_flow_configuration(self):
        controller = ConfigController()
        controller.setStringValue("model", "cellpose")

        self.assertEqual(controller.currentConfig["postprocessing"], "cellpose")
        self.assertIn("cellpose", controller.availableModels)
        self.assertIn("cellpose", controller.availablePostprocessors)
        keys = {field["key"] for field in controller.currentModelFields}
        self.assertIn("cellpose_flow_threshold", keys)
        self.assertIn("cellpose_dynamics_iterations", keys)

    def test_cellvit_selection_exposes_transformer_and_hv_configuration(self):
        controller = ConfigController()
        controller.setStringValue("model", "cellvit")

        self.assertEqual(controller.currentConfig["postprocessing"], "cellvit")
        self.assertIn("cellvit", controller.availableModels)
        self.assertIn("cellvit", controller.availablePostprocessors)
        keys = {field["key"] for field in controller.currentModelFields}
        self.assertIn("cellvit_embed_dim", keys)
        self.assertIn("cellvit_depth", keys)
        self.assertIn("cellvit_marker_threshold", keys)

    def test_all_model_specific_editors_are_left_aligned(self):
        controller = ConfigController()

        for model_name in controller.availableModels:
            controller.setStringValue("model", model_name)
            fields = controller.currentModelFields
            self.assertTrue(fields, model_name)
            self.assertTrue(
                all(field["align_editor_left"] for field in fields),
                model_name,
            )

    def test_sleep_policy_guard_restores_original_ac_and_dc_timeouts(self):
        scheme_guid = "381b4222-f694-41f0-9685-ff5bb260df2e"
        commands = []

        def run_command(command, **_kwargs):
            commands.append(command)
            if command[1] == "/getactivescheme":
                return PowerCfgResult(stdout=f"Power Scheme GUID: {scheme_guid}")
            if command[1] == "/query":
                return PowerCfgResult(stdout=(
                    "Current AC Power Setting Index: 0x00000708\n"
                    "Current DC Power Setting Index: 0x00000384\n"
                ))
            return PowerCfgResult()

        guard = SleepPolicyGuard(platform_name="nt", command_runner=run_command)

        self.assertTrue(guard.disable_sleep())
        self.assertTrue(guard.active)
        self.assertTrue(guard.restore())
        self.assertFalse(guard.active)
        self.assertIn(
            ["powercfg", "/setacvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", "0"],
            commands,
        )
        self.assertIn(
            ["powercfg", "/setdcvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", "0"],
            commands,
        )
        self.assertIn(
            ["powercfg", "/setacvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", "1800"],
            commands,
        )
        self.assertIn(
            ["powercfg", "/setdcvalueindex", scheme_guid, "SUB_SLEEP", "STANDBYIDLE", "900"],
            commands,
        )

    def test_sleep_policy_guard_is_a_noop_outside_windows(self):
        commands = []
        guard = SleepPolicyGuard(
            platform_name="posix",
            command_runner=lambda command, **kwargs: commands.append(command),
        )

        self.assertFalse(guard.disable_sleep())
        self.assertFalse(guard.restore())
        self.assertEqual(commands, [])

    def test_config_queue_accepts_ten_tabs(self):
        controller = ConfigController()
        for _ in range(MAX_EXPERIMENT_QUEUE_SIZE - 1):
            self.assertTrue(controller.addTab())

        self.assertEqual(controller.count, 10)
        self.assertEqual(controller.maximumCount, 10)
        self.assertEqual(controller.queueConfigFolder, "generated_files/queues/config")
        self.assertEqual(controller.benchmarkPresetFolder, "config/benchmark_presets")
        self.assertFalse(controller.addTab())

    def test_loaded_presets_track_modifications(self):
        controller = ConfigController()

        self.assertTrue(controller.benchmarkPresetFolderUrl.startswith("file:"))
        preset_paths = [
            str(BUILTIN_PRESET_ROOT / "unet_baseline.json"),
            str(BUILTIN_PRESET_ROOT / "distancemap_unet_baseline.json"),
        ]
        self.assertTrue(controller.loadPresetFiles(preset_paths))
        self.assertEqual(controller.count, 3)
        self.assertTrue(controller.currentPresetName)
        self.assertEqual(controller.currentPresetStatus, "Unmodified")

        original_epochs = controller.currentConfig["epochs"]
        controller.setIntValue("epochs", original_epochs + 1)
        self.assertEqual(controller.currentPresetStatus, "Modified")
        self.assertIn("_benchmark_preset", controller.currentConfig)

    def test_saved_presets_roundtrip_the_complete_train_eval_configuration(self):
        controller = ConfigController()
        controller.setCurrentName("Custom training")
        controller.setStringValue("model", "unet")
        controller.setIntValue("epochs", 13)
        controller.setIntValue("training_seed", 123)
        controller.setStringValue("train_dataset", "consep")
        controller.setImagePreprocessingEnabled(True)
        controller.editImagePreprocessing()
        editor = controller.imagePreprocessingEditor
        editor.setAmount("median", 47)
        editor.setParameter("median", "kernel_size", 5)
        editor.apply()
        editor.discard()
        expected = controller.currentConfig
        with tempfile.TemporaryDirectory() as directory, patch(
            "gui.backend.config_controller.SAVED_PRESET_ROOT", Path(directory),
        ):
            self.assertTrue(controller.prepareSavedPresetFolder())
            self.assertEqual(Path(QUrl(controller.savedPresetFolderUrl).toLocalFile()), Path(directory))
            self.assertEqual(Path(QUrl(controller.presetSaveFileUrl).toLocalFile()).name, "Custom_training.json")
            path = Path(directory) / "Custom preset"
            self.assertTrue(controller.saveCurrentPreset(QUrl.fromLocalFile(str(path)).toString()))
            saved_path = path.with_suffix(".json")
            self.assertEqual(json.loads(saved_path.read_text(encoding="utf-8")), expected)
            self.assertEqual(controller.count, 1)
            self.assertTrue(controller.loadSavedPresetFiles([QUrl.fromLocalFile(str(saved_path))]))
            self.assertEqual(controller.count, 2)
            self.assertEqual(controller.currentName, "Custom preset")
            self.assertEqual(controller.currentConfig, expected)
            controller.setIntValue("epochs", 99)
            controller.selectTab(0)
            self.assertEqual(controller.currentConfig["epochs"], 13)

    def test_saved_preset_loading_is_atomic_and_respects_the_tab_limit(self):
        controller = ConfigController()
        with tempfile.TemporaryDirectory() as directory:
            valid = Path(directory) / "valid.json"
            invalid = Path(directory) / "invalid.json"
            self.assertTrue(controller.saveCurrentPreset(str(valid)))
            invalid.write_text('{"model": "does_not_exist"}', encoding="utf-8")
            before = controller.currentConfig
            self.assertFalse(controller.loadSavedPresetFiles([str(valid), str(invalid)]))
            self.assertEqual(controller.count, 1)
            self.assertEqual(controller.currentConfig, before)
            self.assertIn("Could not load saved presets", controller.message)
            self.assertFalse(controller.saveCurrentPreset(str(Path(directory) / "wrong.txt")))
            self.assertFalse((Path(directory) / "wrong.txt").exists())
            for _ in range(MAX_EXPERIMENT_QUEUE_SIZE - 1):
                controller.addTab()
            self.assertFalse(controller.loadSavedPresetFiles([str(valid)]))
            self.assertEqual(controller.count, MAX_EXPERIMENT_QUEUE_SIZE)
            controller.clearTabs()
            self.assertFalse(controller.saveCurrentPreset(str(valid)))

    def test_config_tabs_can_be_reordered(self):
        controller = ConfigController()
        controller.setCurrentName("First")
        controller.addTab()
        controller.setCurrentName("Second")
        controller.addTab()
        controller.setCurrentName("Third")

        self.assertTrue(controller.moveTab(2, 0))
        self.assertEqual(
            [tab["name"] for tab in controller.tabs],
            ["Third", "First", "Second"],
        )
        self.assertEqual(controller.currentIndex, 0)
        self.assertEqual(controller.currentName, "Third")

    def test_all_config_tabs_can_be_removed(self):
        controller = ConfigController()
        controller.addTab()
        self.assertEqual(controller.count, 2)

        controller.clearTabs()

        self.assertEqual(controller.count, 0)
        self.assertEqual(controller.currentIndex, -1)
        self.assertEqual(controller.currentConfig, {})

    def test_main_qml_loads_without_warnings(self):
        engine = QQmlApplicationEngine()
        config_controller = ConfigController()
        engine.addImageProvider("imagepreprocessing", config_controller.imagePreprocessingEditor.provider)
        log_model = LogModel()
        temporary_directory = tempfile.TemporaryDirectory()
        evaluation_root = Path(temporary_directory.name)
        evaluation_run = evaluation_root / "qml_run"
        (evaluation_run / "plots").mkdir(parents=True)
        (evaluation_run / "eval_visuals").mkdir()
        (evaluation_run / "summary.json").write_text(
            json.dumps({"eval_dice_mean": 0.8, "eval_pq_mean": 0.6}),
            encoding="utf-8",
        )
        (evaluation_run / "config.json").write_text(
            json.dumps({"model": "unet", "eval_dataset": "consep", "tile_size": 256}),
            encoding="utf-8",
        )
        run_evaluation_controller = RunEvaluationController(runs_root=evaluation_root)
        (evaluation_run / "checkpoint.pth").write_bytes(b"checkpoint")
        run_evaluation_controller.openRun(str(evaluation_run))
        diagnostics_controller = DiagnosticsController()
        diagnostics_controller._handle_success("Python: OK - 3.12\nCUDA: WARNING - not available\n")
        legacy_export = evaluation_run / "onnx_exports" / "20261130_120000_ONNX"
        legacy_export.mkdir(parents=True)
        (legacy_export / "model.onnx").write_bytes(b"legacy")
        (legacy_export / "metadata.json").write_text(json.dumps({
            "model": "unet", "source_run": str(evaluation_run),
            "input": {"shape": [1, 3, 256, 256]}, "verification": {"status": "passed"},
        }), encoding="utf-8")
        context_objects = {
            "guiController": GuiController(),
            "configController": config_controller,
            "runModel": RunListModel(root=evaluation_root),
            "logModel": log_model,
            "queueController": QueueController(config_controller, log_model),
            "compareController": CompareController(),
            "testController": TestController(),
            "predictionController": PredictionController(),
            "onnxExportController": OnnxExportController(),
            "runEvaluationController": run_evaluation_controller,
            "diagnosticsController": diagnostics_controller,
            "comparisonModel": ComparisonListModel(),
            "exportedRunModel": ExportedRunListModel(root=evaluation_run / "onnx_exports"),
        }
        for name, value in context_objects.items():
            engine.rootContext().setContextProperty(name, value)
        warnings = []
        engine.warnings.connect(
            lambda items: warnings.extend(item.toString() for item in items)
        )

        engine.load(QUrl.fromLocalFile(str(ROOT_DIR / "gui" / "qml" / "Main.qml")))
        self.app.processEvents()

        self.assertTrue(engine.rootObjects())
        self.assertEqual(warnings, [])
        window = engine.rootObjects()[0]
        benchmark_button = window.findChild(QObject, "trainEvalLoadBenchmarkPresetButton")
        save_button = window.findChild(QObject, "trainEvalSavePresetButton")
        load_button = window.findChild(QObject, "trainEvalLoadPresetButton")
        self.assertEqual(save_button.property("text"), "Save as preset")
        self.assertEqual(load_button.property("text"), "Load preset")
        self.assertEqual(save_button.parentItem(), benchmark_button.parentItem())
        self.assertEqual(load_button.parentItem(), benchmark_button.parentItem())
        self.assertLess(benchmark_button.x(), save_button.x())
        self.assertLess(save_button.x(), load_button.x())
        enabled_switch = window.findChild(QObject, "trainEvalConfigEnabledSwitch")
        self.assertEqual(enabled_switch.parentItem(), benchmark_button.parentItem())
        self.assertLessEqual(enabled_switch.x() + enabled_switch.width(), benchmark_button.x())
        for action in (benchmark_button, save_button, load_button,
                       window.findChild(QObject, "trainEvalDefaultConfigButton"),
                       window.findChild(QObject, "trainEvalCloseAllConfigsButton")):
            self.assertEqual(action.width(), 36)
            self.assertEqual(action.height(), 36)
        for name in ("trainEvalSavePresetDialog", "trainEvalLoadPresetDialog"):
            chooser = window.findChild(QObject, name)
            self.assertIsNotNone(chooser)
            self.assertEqual(chooser.property("acceptLabel"), "")
            self.assertEqual(chooser.property("rejectLabel"), "")
            self.assertEqual(chooser.property("currentFolder").toString(), config_controller.savedPresetFolderUrl)
        self.assertIsNone(window.findChild(QObject, "imagePreprocessingSavePreset"))
        settings_button = window.findChild(QObject, "imagePreprocessingSettingsButton")
        enable = window.findChild(QObject, "imagePreprocessingEnable")
        self.assertIsNotNone(settings_button)
        self.assertIsNotNone(enable)
        config_controller.setImagePreprocessingEnabled(True)
        self.app.processEvents()
        self.assertTrue(enable.property("checked"))
        QMetaObject.invokeMethod(settings_button, "clicked")
        self.app.processEvents()
        image_window = window.findChild(QObject, "imagePreprocessingWindow")
        self.assertIsNotNone(image_window)
        self.assertTrue(image_window.property("visible"))
        self.assertEqual(config_controller.imagePreprocessingEditor.filters.rowCount(), 15)
        def find_preview_item(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                found = find_preview_item(child, name)
                if found is not None:
                    return found
            return None
        amount = find_preview_item(image_window.contentItem(), "imagePreprocessingAmount_clahe")
        self.assertIsNotNone(amount)
        amount.setProperty("value", 64)
        QMetaObject.invokeMethod(amount, "moved")
        toggle = find_preview_item(image_window.contentItem(), "imagePreprocessingParameters_clahe")
        toggle.setProperty("checked", True)
        self.app.processEvents()
        parameter = find_preview_item(image_window.contentItem(), "imagePreprocessingParameter_clahe_clip_limit")
        self.assertIsNotNone(parameter)
        parameter.setProperty("value", 2.25)
        QMetaObject.invokeMethod(parameter, "moved")
        apply_button = image_window.findChild(QObject, "imagePreprocessingApply")
        QMetaObject.invokeMethod(apply_button, "clicked")
        self.app.processEvents()
        self.assertFalse(image_window.property("visible"))
        steps = config_controller.currentConfig["image_preprocessing_steps"]
        self.assertEqual(steps[0]["amount"], 64)
        self.assertEqual(steps[0]["parameters"]["clip_limit"], 2.25)
        self.assertEqual(warnings, [])
        QMetaObject.invokeMethod(image_window, "close")
        config_controller.setImagePreprocessingEnabled(False)
        map_selector = window.findChild(QObject, "postprocessingFilterSelector")
        self.assertIsNotNone(map_selector)
        for method in config_controller.availablePostprocessingFilters:
            config_controller.setStringValue("postprocessing_filter", method)
            self.app.processEvents()
            self.assertEqual(map_selector.property("currentText"), method)
        self.assertEqual(warnings, [])
        english_boxes = window.findChildren(QObject, "englishDialogButtonBox")
        self.assertEqual(len(english_boxes), 6)
        buttons = [item for item in window.findChildren(QObject)
                   if item.objectName().startswith("englishDialogButton_")]
        labels = [button.property("text") for button in buttons]
        self.assertEqual(sorted(labels), sorted(["Yes", "No"] * 4 + ["OK"] * 2))
        files = window.findChildren(QObject, "nativeFileDialog")
        folders = window.findChildren(QObject, "nativeFolderDialog")
        self.assertEqual(len(files), 2)
        self.assertEqual(len(folders), 2)
        for chooser in files + folders:
            self.assertEqual(chooser.property("acceptLabel"), "")
            self.assertEqual(chooser.property("rejectLabel"), "")
        onnx_dialog = window.findChild(QObject, "onnxExportDialog")
        self.assertIsNotNone(onnx_dialog)
        export_button = window.findChild(QObject, "savedRunsOnnxExportButton")
        load_button = window.findChild(QObject, "savedRunsLoadButton")
        self.assertIsNotNone(export_button)
        self.assertIsNotNone(load_button)
        self.assertEqual(load_button.property("text"), "Load runs to Train && Eval")
        self.assertFalse(export_button.property("enabled"))
        context_objects["runModel"].toggleSelected(0)
        self.app.processEvents()
        self.assertTrue(export_button.property("enabled"))
        QMetaObject.invokeMethod(export_button, "clicked")
        self.app.processEvents()
        self.assertEqual(onnx_dialog.property("sourceRun"), str(evaluation_run.resolve()))
        self.assertTrue(onnx_dialog.property("visible"))
        size_label = window.findChild(QObject, "onnxInputSizeLabel")
        self.assertIsNotNone(size_label)
        self.assertEqual(size_label.property("text"), "256 × 256 px")
        self.assertTrue(window.findChild(QObject, "onnxExportStartButton").property("enabled"))
        self.assertEqual(warnings, [])
        QMetaObject.invokeMethod(onnx_dialog, "close")
        for page_index in range(9):
            context_objects["guiController"].navigate(page_index)
            self.app.processEvents()
        self.assertIsNotNone(window.findChild(QObject, "exportedRunsPage"))
        context_objects["guiController"].navigate(4)
        self.app.processEvents()
        export_list = window.findChild(QObject, "exportedRunsList")
        self.assertEqual(export_list.property("count"), 1)
        QMetaObject.invokeMethod(export_list, "forceLayout")
        self.app.processEvents()
        def find_visual_item(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                found = find_visual_item(child, name)
                if found is not None:
                    return found
            return None
        details_button = find_visual_item(export_list, "exportedRunDetailsButton")
        self.assertIsNotNone(details_button)
        QMetaObject.invokeMethod(details_button, "clicked")
        self.app.processEvents()
        details_dialog = window.findChild(QObject, "exportedRunDetailsDialog")
        self.assertTrue(details_dialog.property("visible"))
        self.assertIn('"model": "unet"', details_dialog.property("details"))
        QMetaObject.invokeMethod(details_dialog, "close")
        self.assertEqual(warnings, [])
        context_objects["guiController"].navigate(0)
        self.app.processEvents()
        self.assertEqual(window.property("minimumWidth"), 1560)
        window.setProperty("width", 1100)
        window.setProperty("height", 700)
        log_model.append("\n".join(f"Log line {index}" for index in range(100)))
        self.app.processEvents()
        log_panel = window.findChild(QObject, "trainEvalLogPanel")
        log_scroll = window.findChild(QObject, "trainEvalLogScrollView")
        log_text = window.findChild(QObject, "trainEvalLogTextArea")
        execute_button = window.findChild(QObject, "trainEvalExecuteButton")
        control_scroll = window.findChild(QObject, "trainEvalControlScroll")
        config_scroll = window.findChild(QObject, "trainEvalConfigScroll")
        config_content = window.findChild(QObject, "trainEvalConfigContent")
        self.assertIsNotNone(log_panel)
        self.assertIsNotNone(log_scroll)
        self.assertIsNotNone(log_text)
        self.assertIsNotNone(execute_button)
        self.assertIsNotNone(control_scroll)
        self.assertIsNotNone(config_scroll)
        self.assertIsNotNone(config_content)
        self.assertGreater(
            control_scroll.property("contentHeight"),
            control_scroll.property("height"),
        )
        self.assertGreaterEqual(log_panel.property("height"), 150)
        self.assertLessEqual(
            log_panel.property("y") + log_panel.property("height"),
            log_panel.parent().property("height") + 1,
        )
        self.assertGreater(
            log_text.property("contentHeight"),
            log_scroll.property("height"),
        )
        context_objects["queueController"]._set_running(True)
        self.app.processEvents()
        self.assertTrue(config_scroll.property("enabled"))
        self.assertFalse(config_content.property("enabled"))
        context_objects["queueController"]._set_running(False)
        temporary_directory.cleanup()

    def test_onnx_controller_rejects_run_without_checkpoint(self):
        controller = OnnxExportController()
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "config.json").write_text('{"model": "unet"}')
            self.assertFalse(controller.startExport(directory))
            self.assertFalse(controller.running)
            self.assertIn("checkpoint.pth", controller.errorMessage)

    def test_exported_runs_list_filters_incomplete_exports_and_preserves_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "exported_runs"
            model = ExportedRunListModel(root=root)
            self.assertEqual(model.count, 0)
            root.mkdir()
            for name in ["20261130_120000_ONNX", "20261130_120001_ONNX", ".onnx-export-incomplete", "incomplete_ONNX"]:
                export = root / name
                export.mkdir()
                (export / "model.onnx").write_bytes(b"onnx")
                if name == "incomplete_ONNX":
                    continue
                (export / "metadata.json").write_text(json.dumps({
                    "model": "cellpose", "source_run": "C:/saved runs/deleted_source",
                    "input": {"shape": [1, 3, 256, 256]}, "verification": {"status": "passed"},
                }), encoding="utf-8")
                (export / "README.md").write_text("# Export", encoding="utf-8")
            os.utime(root / "20261130_120000_ONNX" / "model.onnx", (100, 100))
            os.utime(root / "20261130_120001_ONNX" / "model.onnx", (200, 200))
            model.refresh()
            self.assertEqual(model.count, 2)
            roles = {value.decode(): key for key, value in model.roleNames().items()}
            first = model.index(0, 0)
            self.assertEqual(model.data(first, roles["exportName"]), "20261130_120001_ONNX")
            self.assertEqual(model.data(first, roles["modelName"]), "cellpose")
            self.assertEqual(model.data(first, roles["sourceRun"]), "C:/saved runs/deleted_source")
            self.assertEqual(model.data(first, roles["inputShape"]), "1 × 3 × 256 × 256")
            self.assertEqual(model.data(first, roles["verification"]), "passed")
            self.assertTrue(model.data(first, roles["folderUrl"]).startswith("file:"))
            self.assertIn('"model": "cellpose"', model.data(first, roles["detailsText"]))
            (root / "20261130_120001_ONNX" / "metadata.json").write_text("not JSON")
            model.refresh()
            self.assertEqual(model.data(first, roles["verification"]), "Invalid metadata")

    def test_exported_runs_reads_embedded_metadata_without_companion_files(self):
        try:
            import onnx
        except ImportError:
            self.skipTest("ONNX dependency not installed")
        from pipeline.export.onnx_metadata import embed_export_metadata
        with tempfile.TemporaryDirectory() as directory:
            export = Path(directory) / "20261130_120000_ONNX"
            export.mkdir()
            graph = onnx.helper.make_graph([], "test", [], [])
            model = onnx.helper.make_model(graph)
            embed_export_metadata(model, {"model": "unet", "source_run": "saved_run",
                "input": {"shape": [1, 3, 256, 256]}, "verification": {"status": "passed"}}, "Export")
            onnx.save_model(model, str(export / "model.onnx"))
            browser = ExportedRunListModel(root=directory)
            roles = {value.decode(): key for key, value in browser.roleNames().items()}
            self.assertEqual(browser.count, 1)
            self.assertEqual(browser.data(browser.index(0, 0), roles["modelName"]), "unet")
            self.assertEqual(browser.data(browser.index(0, 0), roles["verification"]), "passed")
            self.assertEqual({p.name for p in export.iterdir()}, {"model.onnx"})

    def test_onnx_controller_starts_background_tool_and_reads_result(self):
        from unittest.mock import patch
        controller = OnnxExportController()
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            (run / "config.json").write_text('{"model": "unet", "tile_size": 128}')
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            with patch.object(controller, "_start_tool", return_value=True) as start:
                self.assertTrue(controller.prepareExport(str(run)))
                self.assertEqual(controller.inputSize, 128)
                self.assertTrue(controller.startExport(str(run)))
                self.assertEqual(start.call_args.args[0],
                                 ["tools/export_onnx.py", str(run.resolve())])
            output = run / "export"
            output.mkdir()
            try:
                import onnx
            except ImportError:
                self.skipTest("ONNX dependency not installed")
            from pipeline.export.onnx_metadata import embed_export_metadata
            exported = onnx.helper.make_model(onnx.helper.make_graph([], "test", [], []))
            embed_export_metadata(exported, {"verification": {"status": "passed"}}, "Export")
            onnx.save_model(exported, str(output / "model.onnx"))
            controller._handle_success(f"Exported ONNX: {output}\n")
            self.assertEqual(controller.resultPath, str(output.resolve()))
            self.assertTrue(controller.resultUrl.startswith("file:"))

    def test_onnx_controller_clears_size_when_next_run_has_no_saved_geometry(self):
        controller = OnnxExportController()
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            (run / "config.json").write_text('{"model": "unet", "tile_size": 256}')
            self.assertTrue(controller.prepareExport(str(run)))
            self.assertEqual(controller.inputSize, 256)
            (run / "config.json").write_text('{"model": "unet"}')
            self.assertFalse(controller.prepareExport(str(run)))
            self.assertEqual(controller.inputSize, 0)
            self.assertFalse(controller.canExport)
            self.assertIn("tile_size", controller.errorMessage)

    def test_queue_controller_extracts_carriage_return_progress(self):
        config_controller = ConfigController()
        log_model = LogModel()
        controller = QueueController(config_controller, log_model)

        controller._consume_output(
            "Preparing data\n\rTraining batches [###############---------------] "
            " 50.00% (5/10) | Elapsed Time: 1.2s"
        )

        self.assertEqual(controller.progressLabel, "Training batches")
        self.assertEqual(controller.progressDetail, "5 / 10 | Elapsed Time: 1.2s")
        self.assertEqual(controller.stageProgress["train"]["detail"], "5 / 10")
        self.assertEqual(controller.stageProgress["train"]["elapsedTime"], "1s")
        self.assertAlmostEqual(controller.progressValue, 0.5)
        self.assertIn("Preparing data", log_model.text)
        self.assertNotIn("Training batches", log_model.text)

    def test_configuration_badges_follow_runs_and_preserve_pending_after_failure(self):
        configs = ConfigController()
        configs.addTab()
        configs.addTab()
        controller = QueueController(configs, LogModel())
        ids = [tab["id"] for tab in configs.tabs]
        with patch.object(configs, "enabled_config_paths", return_value=["unused.json"]), \
                patch.object(controller._process, "start"):
            self.assertTrue(controller.startQueue())
        self.assertEqual(list(controller.configurationStates.values()), ["queued"] * 3)
        controller._on_started()
        self.assertEqual(controller.configurationStates[ids[0]], "running")
        controller._consume_output("PIPELINE_STAGE|train|completed\n")
        self.assertEqual(controller.configurationStates[ids[0]], "running")
        controller._consume_output("End of run.\nPIPELINE_STAGE|preprocess|started\n")
        self.assertEqual(list(controller.configurationStates.values()), ["completed", "running", "queued"])
        controller._on_finished(1, None)
        self.assertEqual(list(controller.configurationStates.values()), ["completed", "failed", "queued"])
        # Editing a completed configuration must not leave a stale green badge.
        configs.selectTab(0)
        self.assertEqual(controller.configurationStates[ids[0]], "completed")
        configs.setIntValue("epochs", configs.currentConfig["epochs"] + 1)
        self.assertNotIn(ids[0], controller.configurationStates)
        self.assertEqual(controller.configurationStates[ids[1]], "failed")

    def test_configuration_badges_complete_stop_and_reset_for_next_queue(self):
        configs = ConfigController()
        controller = QueueController(configs, LogModel())
        key = configs.tabs[0]["id"]
        with patch.object(configs, "enabled_config_paths", return_value=["unused.json"]), \
                patch.object(controller._process, "start"):
            controller.startQueue()
            controller._on_started()
            controller._consume_output("End of run.\n")
            controller._on_finished(0, None)
            self.assertEqual(controller.configurationStates[key], "completed")
            controller.startQueue()
            self.assertEqual(controller.configurationStates[key], "queued")
            controller._on_started()
            controller._stop_requested = True
            controller._on_finished(1, None)
            self.assertEqual(controller.configurationStates[key], "stopped")
            controller.startQueue()
            controller._on_error("Failed to start")
            self.assertEqual(controller.configurationStates[key], "failed")

    def test_training_progress_keeps_elapsed_time_visible_in_narrow_panel(self):
        controller = QueueController(ConfigController(), LogModel())
        controller._consume_output(
            "Training batches [###-------] 36.00% (36/100) | Elapsed Time: 12h 34m 56.7s\n"
        )
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("queueController", controller)
        engine.loadData(b'''
import QtQuick
import QtQuick.Window
import "components"
Window {
    width: 400
    height: 350
    visible: true
    ExecutionProgress { anchors.left: parent.left; anchors.right: parent.right }
}
''', QUrl.fromLocalFile(str(ROOT_DIR / "gui" / "qml" / "ProgressPreview.qml")))
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        self.app.processEvents()

        def find_detail(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                found = find_detail(child, name)
                if found is not None:
                    return found
            return None

        detail = find_detail(window.contentItem(), "executionProgressDetail_Training batches")
        self.assertIsNotNone(detail)
        self.assertEqual(detail.property("text"), "36 / 100")
        self.assertFalse(detail.property("truncated"))
        self.assertGreaterEqual(detail.height(), detail.property("contentHeight"))
        for label in ("Preprocessing", "Training batches", "Epochs completed", "Evaluation"):
            timing = find_detail(window.contentItem(), "executionProgressTime_" + label)
            self.assertIsNotNone(timing)
            self.assertIn("Elapsed Time:", timing.property("text"))
            self.assertIn("Estimated Time:", timing.property("text"))
            self.assertFalse(timing.property("truncated"))
        window.close()

    def test_epoch_waits_for_training_and_preprocessing_has_no_duplicate_label(self):
        controller = QueueController(ConfigController(), LogModel())
        controller._run_plans = [{"modes": ["preprocess", "train", "eval"], "epochs": 4}]
        controller._sync_epoch_progress()
        self.assertEqual(controller.epochProgressDetail, "Waiting")
        controller._consume_output("PIPELINE_STAGE|preprocess|started\n")
        controller._consume_output("Preprocessing Monuseg Dataset [#---------] 10.00% (10/100) | Elapsed Time: 2s\n")
        self.assertEqual(controller.stageProgress["preprocess"]["detail"], "Monuseg Dataset | 10 / 100")
        self.assertEqual(controller.stageProgress["preprocess"]["elapsedTime"], "2s")
        self.assertEqual(controller.stageProgress["preprocess"]["estimatedTime"], "~ 18s")
        self.assertEqual(controller.epochProgressDetail, "Waiting")
        self.assertEqual(controller.epochProgressTiming["elapsedTime"], "--")
        controller._consume_output("PIPELINE_STAGE|preprocess|completed\nPIPELINE_STAGE|train|started\n")
        self.assertEqual(controller.epochProgressDetail, "0 / 4")
        self.assertEqual(controller.epochProgressTiming["estimatedTime"], "Calculating...")

    def test_batch_and_epoch_time_estimates_have_different_scopes(self):
        from unittest.mock import patch

        controller = QueueController(ConfigController(), LogModel())
        controller._run_plans = [{"modes": ["train"], "epochs": 4}]
        with patch("gui.backend.progress_timing.time.monotonic", return_value=100):
            controller._consume_output("PIPELINE_STAGE|train|started\nEpoch: 1\n")
        with patch("gui.backend.progress_timing.time.monotonic", return_value=110):
            controller._consume_output("Training batches [#####-----] 50.00% (50/100) | Elapsed Time: 10s\n")
            self.assertEqual(controller.stageProgress["train"]["estimatedTime"], "~ 10s")
            self.assertEqual(controller.epochProgressTiming["estimatedTime"], "~ 1m 10s")
        with patch("gui.backend.progress_timing.time.monotonic", return_value=120):
            controller._consume_output("Epoch: 2\n")
            self.assertEqual(controller.stageProgress["train"]["elapsedTime"], "0s")
            self.assertEqual(controller.epochProgressTiming["elapsedTime"], "20s")

    def test_queue_controller_retains_separate_stage_progress(self):
        controller = QueueController(ConfigController(), LogModel())
        controller._run_plans = [
            {"modes": ["preprocess", "train", "eval"], "epochs": 2},
            {"modes": ["eval"], "epochs": 2},
        ]
        controller._consume_output("PIPELINE_STAGE|preprocess|started\n")
        controller._consume_output("Preprocessing Train Dataset [#####-----] 50.00% (5/10)\n")
        self.assertEqual(controller.stageProgress["preprocess"]["value"], 0.5)
        controller._consume_output("Removing empty-annotation samples [##--------] 20.00% (2/10)\n")
        self.assertIn("Removing empty", controller.stageProgress["preprocess"]["detail"])
        controller._consume_output("PIPELINE_STAGE|preprocess|completed\nPIPELINE_STAGE|train|started\n")
        controller._consume_output("Epoch: 1\nTraining batches [#####-----] 50.00% (5/10)\n")
        self.assertEqual(controller.stageProgress["preprocess"]["value"], 1.0)
        self.assertEqual(controller.stageProgress["train"]["value"], 0.5)
        controller._consume_output("PIPELINE_STAGE|train|completed\nPIPELINE_STAGE|eval|started\n")
        controller._consume_output("Evaluation [##########] 100.00% (10/10)\n")
        self.assertAlmostEqual(controller.stageProgress["eval"]["value"], 1 / 3)
        controller._consume_output("Threshold search [#####-----] 50.00% (5/10)\n")
        self.assertAlmostEqual(controller.stageProgress["eval"]["value"], 0.5)
        controller._consume_output("Final metrics [##########] 100.00% (10/10)\n")
        controller._consume_output("PIPELINE_STAGE|eval|completed\n")
        self.assertEqual(controller.stageProgress["eval"]["value"], 1.0)
        controller._consume_output("End of run.\nPIPELINE_STAGE|eval|started\n")
        self.assertEqual(controller.stageProgress["preprocess"]["detail"], "Not enabled")
        self.assertEqual(controller.stageProgress["train"]["value"], 0.0)
        self.assertEqual(controller.stageProgress["eval"]["value"], 0.0)

    def test_queue_controller_counts_completed_epochs_per_run(self):
        controller = QueueController(ConfigController(), LogModel())
        controller._run_plans = [
            {"modes": ["preprocess", "train", "eval"], "epochs": 2},
            {"modes": ["train"], "epochs": 4},
            {"modes": ["eval"], "epochs": 9},
        ]
        controller._consume_output("PIPELINE_STAGE|preprocess|started\nEpoch: 1\n")
        self.assertEqual(controller.epochProgressDetail, "0 / 2")
        controller._consume_output("Training batches [#####-----] 50.00% (5/10)\n")
        self.assertEqual(controller.epochProgressValue, 0.0)
        controller._consume_output("Training batches [##########] 100.00% (10/10)\n")
        self.assertEqual(controller.epochProgressDetail, "1 / 2")
        self.assertEqual(controller.epochProgressValue, 0.5)
        controller._consume_output("Epoch: 2\nTraining batches [----------] 0.00% (0/10)\n")
        self.assertEqual(controller.epochProgressDetail, "1 / 2")
        controller._consume_output("PIPELINE_STAGE|train|completed\nPIPELINE_STAGE|eval|started\n")
        self.assertEqual(controller.epochProgressDetail, "2 / 2")
        self.assertEqual(controller.epochProgressValue, 1.0)
        controller._consume_output("End of run.\nPIPELINE_STAGE|train|started\n")
        self.assertEqual(controller.epochProgressDetail, "0 / 4")
        self.assertEqual(controller.epochProgressValue, 0.0)
        controller._consume_output("End of run.\nPIPELINE_STAGE|eval|started\n")
        self.assertEqual(controller.epochProgressDetail, "Waiting")
        self.assertEqual(controller.epochProgressValue, 0.0)

    def test_queue_controller_tracks_overall_pipeline_stage_progress(self):
        config_controller = ConfigController()
        config_controller.setIntValue("epochs", 2)
        log_model = LogModel()
        controller = QueueController(config_controller, log_model)
        controller._run_plans = config_controller.enabled_run_plans()

        self.assertEqual(controller.preprocessStageState, "pending")
        self.assertEqual(controller.trainingStageState, "pending")
        self.assertEqual(controller.evaluationStageState, "pending")

        controller._consume_output("Epoch: 1\n")
        controller._consume_output(
            "\rTraining batches [###############---------------]  50.00% (5/10)"
        )

        self.assertEqual(controller.overallProgressDetail, "2 / 3")
        self.assertAlmostEqual(controller.overallProgressValue, 1.25 / 3)
        self.assertEqual(controller.preprocessStageState, "complete")
        self.assertEqual(controller.trainingStageState, "running")
        self.assertEqual(controller.evaluationStageState, "pending")

        controller._consume_output("\nEnd of run.\n")
        self.assertEqual(controller.overallProgressDetail, "3 / 3")
        self.assertAlmostEqual(controller.overallProgressValue, 1.0)
        self.assertEqual(controller.preprocessStageState, "complete")
        self.assertEqual(controller.trainingStageState, "complete")
        self.assertEqual(controller.evaluationStageState, "complete")

    def test_queue_controller_tracks_explicit_stage_events_without_logging_them(self):
        config_controller = ConfigController()
        log_model = LogModel()
        controller = QueueController(config_controller, log_model)
        controller._run_plans = config_controller.enabled_run_plans()

        controller._consume_output("PIPELINE_STAGE|preprocess|started\n")
        self.assertEqual(controller.preprocessStageState, "running")
        self.assertNotIn("PIPELINE_STAGE", log_model.text)

        controller._consume_output("PIPELINE_STAGE|preprocess|completed\n")
        controller._consume_output("PIPELINE_STAGE|train|started\n")
        self.assertEqual(controller.preprocessStageState, "complete")
        self.assertEqual(controller.trainingStageState, "running")

        controller._consume_output("PIPELINE_STAGE|train|completed\n")
        controller._consume_output("PIPELINE_STAGE|eval|started\n")
        self.assertEqual(controller.trainingStageState, "complete")
        self.assertEqual(controller.evaluationStageState, "running")

        controller._consume_output("PIPELINE_STAGE|eval|completed\n")
        self.assertEqual(controller.evaluationStageState, "complete")

    def test_queue_controller_distinguishes_failed_and_stopped_stages(self):
        config_controller = ConfigController()
        controller = QueueController(config_controller, LogModel())
        controller._run_plans = config_controller.enabled_run_plans()

        controller._consume_output("PIPELINE_STAGE|train|started\n")
        controller._mark_active_stage_terminal("failed")
        self.assertEqual(controller.trainingStageState, "failed")

        controller._reset_stage_states()
        controller._consume_output("PIPELINE_STAGE|eval|started\n")
        controller._mark_active_stage_terminal("stopped")
        self.assertEqual(controller.evaluationStageState, "stopped")

    def test_queue_stop_resets_overall_progress_immediately(self):
        controller = QueueController(ConfigController(), LogModel())
        controller._set_overall_progress("2 / 3", 0.75)
        controller._set_running(True)

        controller.stopQueue()

        self.assertEqual(controller.overallProgressDetail, "0 / 0")
        self.assertEqual(controller.overallProgressValue, 0.0)
        controller._set_running(False)

    def test_run_list_model_deletes_selected_and_all_run_directories(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            first_run = root / "run_1"
            second_run = root / "run_2"
            first_run.mkdir()
            second_run.mkdir()
            (first_run / "summary.json").write_text(
                '{"model": "unet", "eval_dice_mean": 0.8}',
                encoding="utf-8",
            )

            model = RunListModel(root=root)
            self.assertEqual(model.count, 2)
            model.toggleSelected(0)
            self.assertEqual(model.selectedCount, 1)
            self.assertEqual(model.deleteSelected(), 1)
            self.assertEqual(model.count, 1)

            self.assertEqual(model.deleteAll(), 1)
            self.assertEqual(model.count, 0)
            self.assertTrue(root.is_dir())

    def test_run_list_model_reports_failed_run_and_preserves_selection(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            run = root / "locked_run"
            run.mkdir()
            model = RunListModel(root=root)
            model.toggleSelected(0)

            with patch("gui.backend.run_list_model.shutil.rmtree",
                       side_effect=PermissionError("model.onnx is in use")):
                self.assertEqual(model.deleteSelected(), 0)

            self.assertTrue(run.is_dir())
            self.assertEqual(model.selectedPaths, [str(run.resolve())])
            self.assertIn("Deleted 0 run(s); 1 could not be deleted.", model.operationMessage)
            self.assertIn("locked_run: model.onnx is in use", model.operationMessage)

    def test_run_list_model_continues_after_one_deletion_fails(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            locked = root / "locked_run"
            removable = root / "removable_run"
            locked.mkdir()
            removable.mkdir()
            model = RunListModel(root=root)
            from shutil import rmtree

            def delete_unlocked(path):
                if path == locked.resolve():
                    raise PermissionError("access denied")
                rmtree(path)

            with patch("gui.backend.run_list_model.shutil.rmtree", side_effect=delete_unlocked):
                self.assertEqual(model.deleteAll(), 1)

            self.assertTrue(locked.is_dir())
            self.assertFalse(removable.exists())
            self.assertEqual(model.count, 1)
            self.assertIn("Deleted 1 run(s); 1 could not be deleted.", model.operationMessage)
            self.assertIn("locked_run: access denied", model.operationMessage)

    def test_run_configs_replace_only_last_workspace_tabs_on_overflow(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            run_paths = []
            for index in range(3):
                run_path = root / f"run_{index + 1}"
                run_path.mkdir()
                (run_path / "config.json").write_text(
                    json.dumps({"epochs": 100 + index}),
                    encoding="utf-8",
                )
                run_paths.append(str(run_path))

            controller = ConfigController(runs_root=root)
            controller.setCurrentName("Existing 1")
            controller.addTab()
            controller.setCurrentName("Existing 2")
            controller.addTab()
            controller.setCurrentName("Existing 3")
            for index in range(3, 8):
                controller.addTab()
                controller.setCurrentName(f"Existing {index + 1}")

            self.assertFalse(controller.importRunConfigs(run_paths, False))
            self.assertEqual(controller.count, 8)

            self.assertTrue(controller.importRunConfigs(run_paths, True))
            self.assertEqual(controller.count, 10)
            self.assertEqual(
                [tab["name"] for tab in controller._tabs],
                [
                    "Existing 1", "Existing 2", "Existing 3", "Existing 4",
                    "Existing 5", "Existing 6", "Existing 7",
                    "run_1", "run_2", "run_3",
                ],
            )
            self.assertEqual(
                [tab["config"]["epochs"] for tab in controller._tabs[-3:]],
                [100, 101, 102],
            )

    def test_imported_legacy_run_keeps_its_model_postprocessing_default(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            run_path = root / "legacy_unet"
            run_path.mkdir()
            (run_path / "config.json").write_text(
                json.dumps({"model": "unet"}),
                encoding="utf-8",
            )

            controller = ConfigController(runs_root=root)
            self.assertTrue(controller.importRunConfigs([str(run_path)], False))
            self.assertEqual(
                controller.currentConfig["postprocessing"],
                "connected_components",
            )

    def test_compare_controller_requires_exactly_two_runs(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            controller = CompareController(
                runs_root=temporary_directory,
                output_root=Path(temporary_directory) / "comparisons",
            )

            self.assertFalse(controller.startComparison([]))
            self.assertEqual(controller.status, "Invalid selection")
            self.assertIn("exactly two", controller.errorMessage)

    def test_comparison_list_model_lists_markdown_reports_newest_first(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            older = root / "older.md"
            newer = root / "newer.md"
            older.write_text("# Older", encoding="utf-8")
            newer.write_text("# Newer", encoding="utf-8")
            (root / "ignored.txt").write_text("ignored", encoding="utf-8")
            os.utime(older, (1, 1))
            os.utime(newer, (2, 2))

            model = ComparisonListModel(root=root)

            self.assertEqual(model.count, 2)
            first_index = model.index(0, 0)
            self.assertEqual(
                model.data(first_index, ComparisonListModel.NameRole),
                "newer",
            )

    def test_comparison_list_model_deletes_selected_and_all_reports(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "first.md").write_text("# First", encoding="utf-8")
            (root / "second.md").write_text("# Second", encoding="utf-8")
            unrelated = root / "keep.txt"
            unrelated.write_text("keep", encoding="utf-8")
            model = ComparisonListModel(root=root)

            model.toggleSelected(0)
            self.assertEqual(model.selectedCount, 1)
            self.assertEqual(model.deleteSelected(), 1)
            self.assertEqual(model.count, 1)

            self.assertEqual(model.deleteAll(), 1)
            self.assertEqual(model.count, 0)
            self.assertTrue(root.is_dir())
            self.assertTrue(unrelated.is_file())

    def test_compare_controller_opens_and_closes_saved_report(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            reports = root / "comparisons"
            reports.mkdir()
            report = reports / "saved.md"
            report.write_text(
                "| Metric | Value |\n| --- | --- |\n| Dice | 0.9 |\n"
                "<br>\n\n## Saved comparison\n",
                encoding="utf-8",
            )
            controller = CompareController(
                runs_root=root / "runs",
                output_root=reports,
            )

            self.assertTrue(controller.openReport(str(report)))
            self.assertEqual(controller.comparisonTitle, "saved")
            self.assertIn("Saved comparison", controller.reportText)
            self.assertNotIn("<br>", controller.reportText)
            document = QTextDocument()
            document.setMarkdown(controller.reportText)
            self.assertIn("Saved comparison", document.toPlainText())
            self.assertEqual(document.toHtml().count("<tr>"), 2)
            self.assertIn("Saved comparison", controller.reportHtml)
            self.assertIn("margin-top:36px", controller.reportHtml)
            self.assertNotIn("font-size:x-large; font-weight:700", controller.reportHtml)

            controller.closeReport()
            self.assertEqual(controller.reportPath, "")
            self.assertEqual(controller.reportText, "")

    def test_gui_comparison_uses_the_standard_cli_output_naming(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            baseline = root / "baseline"
            candidate = root / "candidate"
            controller = CompareController(runs_root=root)

            arguments = controller._comparison_arguments(baseline, candidate)

            self.assertEqual(
                arguments,
                ["tools/compare_runs.py", str(baseline), str(candidate)],
            )
            self.assertNotIn("--output", arguments)

    def test_test_controller_invokes_the_standard_test_tool(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            run = root / "source_run"
            run.mkdir()
            dataset_root = root / "datasets"
            (dataset_root / "ConSep").mkdir(parents=True)
            (run / "config.json").write_text(
                json.dumps({
                    "model": "unet",
                    "eval_dataset": "consep",
                    "postprocessing": "connected_components",
                    "use_tiling": True,
                    "tile_size": 256,
                    "tile_stride": 192,
                }),
                encoding="utf-8",
            )
            (run / "summary.json").write_text(
                json.dumps({"eval_prediction_threshold": 0.42}),
                encoding="utf-8",
            )
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            controller = TestController(runs_root=root, dataset_root=dataset_root)
            captured = []
            controller._start_tool = lambda arguments: captured.extend(arguments) or True

            self.assertTrue(controller.startTest(str(run)))
            self.assertEqual(captured, ["-m", "usecases.test", str(run.resolve())])
            self.assertTrue(controller.sourceReady)
            self.assertEqual(controller.sourceDetails["threshold"], "0.4200")

            controller._consume_output("TEST_STAGE|prepare|started\n")
            self.assertEqual(controller.preparationStageState, "running")
            self.assertNotIn("TEST_STAGE", controller.outputText)
            controller._consume_output("TEST_STAGE|prepare|completed\n")
            controller._consume_output("TEST_STAGE|inference|started\n")
            self.assertEqual(controller.preparationStageState, "complete")
            self.assertEqual(controller.inferenceStageState, "running")
            controller._mark_active_stage("stopped")
            self.assertEqual(controller.inferenceStageState, "stopped")

    def test_prediction_controller_builds_cli_arguments(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            runs = root / "runs"
            runs.mkdir()
            run = runs / "source_run"
            run.mkdir()
            (run / "config.json").write_text(
                json.dumps({
                    "model": "unet",
                    "postprocessing": "connected_components",
                    "use_tiling": True,
                    "tile_size": 256,
                    "tile_stride": 192,
                }),
                encoding="utf-8",
            )
            (run / "summary.json").write_text(
                json.dumps({"eval_prediction_threshold": 0.42}),
                encoding="utf-8",
            )
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            image = root / "image.png"
            image.write_bytes(b"image")
            output = root / "predictions"
            controller = PredictionController(
                runs_root=runs,
                predictions_root=output,
            )
            captured = []
            controller._start_tool = lambda arguments: captured.extend(arguments) or True

            self.assertTrue(controller.startPrediction(
                str(run),
                str(image),
                str(output),
                "0.7",
                "CUDA",
                True,
                True,
            ))
            self.assertEqual(captured, [
                "-m",
                "usecases.predict",
                str(run.resolve()),
                "--input",
                str(image.resolve()),
                "--output-dir",
                str(output.resolve()),
                "--threshold",
                "0.7",
                "--device",
                "cuda",
                "--recursive",
                "--no-tiling",
            ])
            self.assertTrue(controller.sourceReady)
            self.assertTrue(controller.inputReady)
            self.assertEqual(controller.inputImageCount, 1)
            self.assertEqual(controller.sourceDetails["threshold"], "0.4200")

            captured.clear()
            self.assertTrue(controller.startPrediction(
                str(run), str(image), "", "", "Auto", False, False
            ))
            self.assertNotIn("--device", captured)

            controller._consume_output("PREDICTION_STAGE|load|started\n")
            self.assertEqual(controller.loadStageState, "running")
            self.assertNotIn("PREDICTION_STAGE", controller.outputText)

    def test_prediction_controller_rejects_invalid_threshold(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            runs = root / "runs"
            runs.mkdir()
            run = runs / "source_run"
            run.mkdir()
            (run / "config.json").write_text(
                json.dumps({"model": "unet"}),
                encoding="utf-8",
            )
            (run / "checkpoint.pth").write_bytes(b"checkpoint")
            image = root / "image.png"
            image.write_bytes(b"image")
            controller = PredictionController(runs_root=runs)

            self.assertFalse(controller.startPrediction(
                str(run), str(image), "", "1.5", "Auto", False, False
            ))
            self.assertIn("between 0 and 1", controller.errorMessage)

    def test_tool_controller_extracts_prediction_progress(self):
        controller = PredictionController()

        controller._consume_output(
            "Loading model\n\rPrediction [###############---------------] "
            " 50.00% (5/10) | Elapsed Time: 1.2s"
        )

        self.assertEqual(controller.progressLabel, "Prediction")
        self.assertEqual(controller.progressDetail, "5 / 10 | Elapsed Time: 1.2s")
        self.assertAlmostEqual(controller.progressValue, 0.5)
        self.assertIn("Loading model", controller.outputText)
        self.assertNotIn("Prediction [", controller.outputText)

    def test_run_evaluation_controller_loads_metrics_and_images(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            run = root / "run_1"
            plots = run / "plots"
            visuals = run / "eval_visuals"
            plots.mkdir(parents=True)
            visuals.mkdir()
            (run / "summary.json").write_text(json.dumps({
                "model": "distancemap_unet",
                "prediction_threshold": 0.45,
                "eval_dice_mean": 0.8,
                "eval_iou_mean": 0.7,
                "eval_aji_mean": 0.6,
                "eval_tp_mean": 12,
                "eval_fp_mean": 3,
                "eval_fn_mean": 4,
            }), encoding="utf-8")
            (run / "config.json").write_text(json.dumps({
                "train_dataset": "consep",
                "eval_dataset": "pannuke",
                "split_strategy": "official",
                "epochs": 10,
            }), encoding="utf-8")
            (plots / "metrics.png").write_bytes(b"png")
            (visuals / "sample.png").write_bytes(b"png")
            controller = RunEvaluationController(runs_root=root)

            self.assertTrue(controller.openRun(str(run)))
            self.assertTrue(controller.isOpen)
            self.assertEqual(controller.overview["Evaluation dataset"], "pannuke")
            self.assertEqual(controller.semanticMetrics[0]["label"], "Dice")
            self.assertEqual(len(controller.plotImages), 1)
            self.assertEqual(len(controller.visualImages), 1)

            controller.closeRun()
            self.assertFalse(controller.isOpen)

    def test_diagnostics_controller_invokes_tool_and_parses_statuses(self):
        controller = DiagnosticsController()
        captured = []
        controller._start_tool = lambda arguments: captured.extend(arguments) or True

        self.assertTrue(controller.startDiagnostics())
        self.assertEqual(captured, ["tools/system_check.py"])

        controller._handle_success(
            "Python: OK - 3.12.0\n"
            "CUDA: WARNING - not available\n"
            "missing-package: MISSING\n"
            "SYSTEM_INFO|Processor|Example CPU\n"
            "SYSTEM_INFO|Installed RAM|32.0 GB\n"
        )
        self.assertEqual(len(controller.items), 3)
        self.assertEqual(controller.items[2]["status"], "ERROR")
        self.assertEqual(controller.overallStatus, "Issues found")
        self.assertEqual(len(controller.systemInfo), 2)
        self.assertEqual(controller.systemInfo[0]["value"], "Example CPU")


if __name__ == "__main__":
    unittest.main()
