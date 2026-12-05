import os
import sys
from pathlib import Path

from PySide6.QtCore import QLocale, QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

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


def configure_application_font(app):
    windows_font = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "segoeui.ttf"
    if windows_font.is_file():
        font_id = QFontDatabase.addApplicationFont(str(windows_font))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            app.setFont(QFont(families[0], 10))


def configure_taskbar_identity():
    if sys.platform == "win32":
        import ctypes

        # Set before creating any windows so Windows uses our icon and grouping.
        set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        result = set_app_id("NucleoBench.Desktop")
        if result < 0:
            raise OSError(f"Could not set NucleoBench taskbar identity: HRESULT {result:#x}")


def main():
    QLocale.setDefault(QLocale("en_US"))
    configure_taskbar_identity()
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    app.setOrganizationName("NucleoBench")
    app.setApplicationName("NucleoBench")
    sleep_policy_guard = SleepPolicyGuard()
    sleep_policy_guard.disable_sleep()
    configure_application_font(app)
    app.setWindowIcon(QIcon(str(ROOT_DIR / "gui" / "assets" / "logo.png")))

    gui_controller = GuiController()
    config_controller = ConfigController()
    run_model = RunListModel()
    log_model = LogModel()
    queue_controller = QueueController(config_controller, log_model)
    compare_controller = CompareController()
    test_controller = TestController()
    prediction_controller = PredictionController()
    onnx_export_controller = OnnxExportController()
    run_evaluation_controller = RunEvaluationController()
    diagnostics_controller = DiagnosticsController()
    comparison_model = ComparisonListModel()
    exported_run_model = ExportedRunListModel(auto_refresh=False)
    app.aboutToQuit.connect(queue_controller.shutdown)
    app.aboutToQuit.connect(compare_controller.shutdown)
    app.aboutToQuit.connect(test_controller.shutdown)
    app.aboutToQuit.connect(prediction_controller.shutdown)
    app.aboutToQuit.connect(onnx_export_controller.shutdown)
    app.aboutToQuit.connect(diagnostics_controller.shutdown)
    app.aboutToQuit.connect(sleep_policy_guard.restore)
    app.aboutToQuit.connect(config_controller.imagePreprocessingEditor.shutdown)
    compare_controller.comparisonCompleted.connect(comparison_model.refresh)
    compare_controller.comparisonCompleted.connect(lambda: gui_controller.navigate(3))
    test_controller.executionCompleted.connect(lambda succeeded: run_model.refresh() if succeeded else None)
    onnx_export_controller.executionCompleted.connect(
        lambda succeeded: exported_run_model.refresh() if succeeded else None
    )

    engine = QQmlApplicationEngine()
    engine.addImageProvider("imagepreprocessing", config_controller.imagePreprocessingEditor.provider)
    context = engine.rootContext()
    context.setContextProperty("guiController", gui_controller)
    context.setContextProperty("configController", config_controller)
    context.setContextProperty("runModel", run_model)
    context.setContextProperty("logModel", log_model)
    context.setContextProperty("queueController", queue_controller)
    context.setContextProperty("compareController", compare_controller)
    context.setContextProperty("testController", test_controller)
    context.setContextProperty("predictionController", prediction_controller)
    context.setContextProperty("onnxExportController", onnx_export_controller)
    context.setContextProperty("runEvaluationController", run_evaluation_controller)
    context.setContextProperty("diagnosticsController", diagnostics_controller)
    context.setContextProperty("comparisonModel", comparison_model)
    context.setContextProperty("exportedRunModel", exported_run_model)

    qml_path = ROOT_DIR / "gui" / "qml" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_path)))
    if not engine.rootObjects():
        sleep_policy_guard.restore()
        return 1
    try:
        return app.exec()
    finally:
        sleep_policy_guard.restore()


if __name__ == "__main__":
    raise SystemExit(main())
