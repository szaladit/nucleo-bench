import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from PySide6.QtGui import QTextDocument

from tools.compare_runs import (
    append_heading,
    append_table,
    direction_for_metric,
    display_metric_name,
    load_run,
    metric_sort_key,
    render_paired_metrics,
    render_report,
    resolve_comparison_role,
)


class CompareRunsTests(unittest.TestCase):
    def test_table_spacing_is_outside_the_markdown_table(self):
        lines = []
        append_table(lines, ["Metric", "Value"], [["Dice", "0.9"]])
        append_heading(lines, "Next section")

        document = QTextDocument()
        document.setMarkdown("\n".join(lines))
        rendered_html = document.toHtml()

        self.assertEqual(rendered_html.count("<tr>"), 2)
        self.assertIn("Next section", document.toPlainText())
        self.assertIn("font-size:x-large", rendered_html)

    def create_eval_run(self, root, name, dice):
        run_dir = Path(root) / name
        run_dir.mkdir()
        (run_dir / "eval_metrics.csv").write_text(
            f"index,dice\n1,{dice}\n",
            encoding="utf-8",
        )
        (run_dir / "eval_resource_usage.csv").write_text(
            "index,elapsed_seconds,cpu_percent\n1,1.0,20.0\n",
            encoding="utf-8",
        )
        return load_run(run_dir)

    def test_eval_fallback_is_labeled_as_evaluation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            baseline = self.create_eval_run(temp_dir, "baseline", 0.5)
            candidate = self.create_eval_run(temp_dir, "candidate", 0.6)
            report = render_report(
                baseline,
                candidate,
                SimpleNamespace(top_samples=1, max_config_diffs=10),
            )

        self.assertIn(">Evaluation CSV statistics</h2>", report)
        self.assertIn(">Eval resource statistics</h2>", report)
        self.assertIn("| eval dice mean | 0.5 | 0.6 | +0.1 | +20.00% | better |", report)
        self.assertIn("- Baseline eval samples: 1", report)
        self.assertNotIn("| eval dice count |", report)
        self.assertNotIn("## Test CSV statistics", report)
        self.assertEqual(report.count('data-layout="two-column"'), 1)
        self.assertIn(
            "&#160;\n\n&#160;\n\n<table width=\"100%\" data-layout=\"two-column\"",
            report,
        )
        self.assertTrue(report.rstrip().endswith("&#160;"))
        self.assertLess(
            report.index(">Summary metrics</h2>"),
            report.index(">Evaluation CSV statistics</h2>"),
        )
        self.assertLess(
            report.index(">Evaluation CSV statistics</h2>"),
            report.index(">Paired evaluation samples</h2>"),
        )
        document = QTextDocument()
        document.setMarkdown(report)
        self.assertIn("Overall assessment", document.toPlainText())

    def test_summary_removes_unscoped_duplicates_and_uses_metric_direction(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            baseline = self.create_eval_run(temp_dir, "baseline", 0.5)
            candidate = self.create_eval_run(temp_dir, "candidate", 0.6)
            baseline["summary"] = {"dice_mean": 0.5, "eval_dice_mean": 0.5}
            candidate["summary"] = {"dice_mean": 0.6, "eval_dice_mean": 0.6}
            report = render_report(
                baseline,
                candidate,
                SimpleNamespace(top_samples=1, max_config_diffs=10),
            )

        summary_section = report.split(">Evaluation CSV statistics</h2>", 1)[0]
        self.assertNotIn("| dice mean |", summary_section)
        self.assertEqual(summary_section.count("| eval dice mean |"), 1)
        self.assertIn(
            "| eval dice mean | 0.5 | 0.6 | +0.1 | +20.00% | better |",
            summary_section,
        )
        self.assertEqual(direction_for_metric("eval_fp_max", -1), "better")

    def test_paired_metric_details_use_requested_grids(self):
        paired = {}
        for metric in ("dice", "iou", "aji", "pq", "sq", "dq", "tp", "fp", "fn"):
            paired[metric] = {
                "shared_count": 1,
                "mean_delta": 0.1,
                "median_delta": 0.1,
                "improved": 1,
                "worsened": 0,
                "same": 0,
                "best": [(1, 0.5, 0.6, 0.1)],
                "worst": [(1, 0.5, 0.6, 0.1)],
            }

        lines = []
        render_paired_metrics(lines, paired)
        report = "\n".join(lines)

        quality_grid = report.split('data-group="quality"', 1)[1].split(
            'data-group="detection"', 1
        )[0]
        detection_grid = report.split('data-group="detection"', 1)[1]
        self.assertEqual(quality_grid.count('<td width="32%" valign="top">'), 12)
        self.assertEqual(detection_grid.count('<td width="32%" valign="top">'), 6)
        self.assertIn(">Segmentation metric sample details</h2>", report)
        self.assertIn(">Detection count sample details</h2>", report)
        self.assertIn('cellspacing="16"', quality_grid)
        self.assertNotIn("&nbsp;", report)
        self.assertNotIn("<br>", report)

    def test_metric_names_and_instance_detection_order_are_consistent(self):
        self.assertEqual(display_metric_name("eval_aji_max"), "eval aji max")
        metrics = ["fn", "aji", "fp", "dq", "tp"]
        self.assertEqual(
            sorted(metrics, key=metric_sort_key),
            ["aji", "dq", "tp", "fp", "fn"],
        )

    def test_mixed_eval_and_test_roles_are_rejected(self):
        baseline = {"metric_role": "eval"}
        candidate = {"metric_role": "test"}
        with self.assertRaisesRegex(ValueError, "different roles"):
            resolve_comparison_role(
                baseline,
                candidate,
                "metric_role",
                "metric CSV files",
            )


if __name__ == "__main__":
    unittest.main()
