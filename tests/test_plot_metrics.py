import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

from tools import plot_metrics


class PlotMetricsTests(unittest.TestCase):
    def make_run(self, directory, selected, maximum):
        run = Path(directory)
        (run / "config.json").write_text(json.dumps({
            "plot_selected_epochs": selected, "plot_max_epochs_per_image": maximum,
        }))
        epochs = [1, 30, 70, 100, 200, 300, 400]
        for filename, fields in (
            ("train_metrics.csv", ["index", "epoch", "loss"]),
            ("train_resource_usage.csv", ["index", "epoch", "elapsed_seconds", "cpu_percent",
                                          "ram_mb", "gpu_memory_mb", "gpu_peak_memory_mb", "gpu_percent"]),
        ):
            with (run / filename).open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                for epoch in epochs:
                    writer.writerow({key: epoch if key == "epoch" else 1 for key in fields})
        return run

    @staticmethod
    def record_plot(series, **kwargs):
        path = kwargs["output_path"]
        path.write_text("test plot")
        return path

    def test_all_epoch_plots_use_the_run_snapshot_instead_of_current_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.make_run(directory, [1, 100, 200, 300, 400], 5)
            with patch.dict(plot_metrics.CONFIG, {"plot_selected_epochs": [1, 30, 70, 100],
                                                 "plot_max_epochs_per_image": 2}):
                with patch.object(plot_metrics, "save_series_plot", side_effect=self.record_plot) as render:
                    created = plot_metrics.plot_run(run)
            self.assertEqual(len(created), 7)  # Detailed loss, smoothed loss and five resource plots.
            for call in render.call_args_list:
                self.assertEqual([item[0] for item in call.args[0]],
                                 ["Epoch 1", "Epoch 100", "Epoch 200", "Epoch 300", "Epoch 400"])

    def test_regeneration_removes_only_obsolete_generated_epoch_chunks(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.make_run(directory, [1, 100, 200, 300, 400], 2)
            with patch.object(plot_metrics, "save_series_plot", side_effect=self.record_plot):
                self.assertEqual(len(plot_metrics.plot_run(run)), 21)
                plots = run / "plots"
                (plots / "custom_plot.png").write_text("keep")
                (run / "config.json").write_text(json.dumps({
                    "plot_selected_epochs": [1, 100, 200, 300, 400], "plot_max_epochs_per_image": 5,
                }))
                created = plot_metrics.plot_run(run)
            self.assertEqual(len(created), 7)
            self.assertEqual({path.name for path in plots.iterdir()},
                             {path.name for path in created} | {"custom_plot.png"})

    def test_malformed_snapshot_is_not_silently_replaced_by_user_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text("not JSON")
            with self.assertRaises(ValueError):
                plot_metrics.plot_run(directory)
            path.write_text("[]")
            with self.assertRaisesRegex(ValueError, "JSON object"):
                plot_metrics.plot_run(directory)

    def test_csv_only_legacy_directory_can_still_use_current_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(plot_metrics.CONFIG, {"plot_selected_epochs": [3], "plot_max_epochs_per_image": 1}):
                self.assertEqual(plot_metrics.load_plot_config(directory)["plot_selected_epochs"], [3])
