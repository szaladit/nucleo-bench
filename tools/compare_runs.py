import argparse
import csv
import html
import json
import math
import os
import sys
from pathlib import Path
from statistics import mean, median
from datetime import datetime


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.sys_config import (
    COMPARE_KEY_METRICS,
    COMPARISONS_ROOT,
    CONFIG_SNAPSHOT_FILENAME,
    DATASET_CODE_BY_DATASET,
    EVAL_METRICS_FILENAME,
    EVAL_RESOURCE_USAGE_FILENAME,
    HIGHER_IS_BETTER_METRICS,
    LOWER_IS_BETTER_METRICS,
    MODEL_CODE_BY_MODEL,
    RELATIVE_DELTA_EPS,
    RUNS_ROOT,
    SUMMARY_FILENAME,
    TEST_METRICS_FILENAME,
    TEST_RESOURCE_USAGE_FILENAME,
    TRAIN_METRICS_FILENAME,
    TRAIN_RESOURCE_USAGE_FILENAME,
)
from utils.run_paths import get_pipeline_code


DEFAULT_RUNS_ROOT = Path(RUNS_ROOT)
DEFAULT_COMPARISONS_ROOT = Path(COMPARISONS_ROOT)
CONFIG_FILENAME = CONFIG_SNAPSHOT_FILENAME
TRAIN_RESOURCE_FILENAME = TRAIN_RESOURCE_USAGE_FILENAME
EVAL_RESOURCE_FILENAME = EVAL_RESOURCE_USAGE_FILENAME
TEST_RESOURCE_FILENAME = TEST_RESOURCE_USAGE_FILENAME
LOWER_IS_BETTER = LOWER_IS_BETTER_METRICS
HIGHER_IS_BETTER = HIGHER_IS_BETTER_METRICS
KEY_METRICS = COMPARE_KEY_METRICS
DATASET_NAME_BY_CODE = {code: name for name, code in DATASET_CODE_BY_DATASET.items()}
MODEL_NAME_BY_CODE = {code: name for name, code in MODEL_CODE_BY_MODEL.items()}
POSTPROCESSING_NAME_BY_CODE = {
    "C": "connected components",
    "W": "watershed",
    "N": "none/unknown",
}
PREPROCESSING_NAME_BY_CODE = {
    "N": "none/basic",
    "T": "tiling",
    "A": "augmentation",
    "B": "tiling + augmentation",
}
METRIC_DISPLAY_ORDER = {
    name: index
    for index, name in enumerate(("dice", "iou", "aji", "pq", "sq", "dq", "tp", "fp", "fn"))
}
STAT_DISPLAY_ORDER = {
    name: index
    for index, name in enumerate(("mean", "median", "min", "max", "count", "last"))
}


def read_json_if_exists(path):
    if not path.exists():
        return {}

    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def read_csv_if_exists(path):
    if not path.exists():
        return []

    with open(path, newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def to_float(value):
    try:
        if value in (None, ""):
            return None
        number = float(value)
    except (TypeError, ValueError):
        return None

    if math.isnan(number) or math.isinf(number):
        return None

    return number


def format_number(value, digits=6):
    if value is None:
        return "n/a"

    return f"{value:.{digits}g}"


def format_delta(value, digits=6):
    if value is None:
        return "n/a"

    sign = "+" if value > 0 else ""
    return f"{sign}{value:.{digits}g}"


def format_percent(value):
    if value is None:
        return "n/a"

    sign = "+" if value > 0 else ""
    return f"{sign}{value:.2f}%"


def display_metric_name(name):
    return str(name).replace("_", " ")


def metric_sort_key(name):
    normalized = str(name).lower()
    stage_order = 0
    for index, prefix in enumerate(("eval_", "test_", "train_"), start=1):
        if normalized.startswith(prefix):
            stage_order = index
            normalized = normalized[len(prefix):]
            break

    stat_name = ""
    for candidate in STAT_DISPLAY_ORDER:
        suffix = f"_{candidate}"
        if normalized.endswith(suffix):
            stat_name = candidate
            normalized = normalized[:-len(suffix)]
            break

    return (
        stage_order,
        METRIC_DISPLAY_ORDER.get(normalized, len(METRIC_DISPLAY_ORDER)),
        normalized,
        STAT_DISPLAY_ORDER.get(stat_name, len(STAT_DISPLAY_ORDER)),
        str(name),
    )


def relative_delta(baseline, candidate):
    if baseline is None or candidate is None:
        return None

    if abs(baseline) < RELATIVE_DELTA_EPS:
        return None

    return ((candidate - baseline) / abs(baseline)) * 100


def direction_for_metric(name, delta):
    if delta is None:
        return ""

    metric_key = name.lower()
    for prefix in ("eval_", "test_", "train_"):
        if metric_key.startswith(prefix):
            metric_key = metric_key[len(prefix):]
            break

    if delta == 0:
        return "same"

    if metric_key.endswith("_count"):
        return "different"

    base_metric = metric_key
    for stat_name in STAT_DISPLAY_ORDER:
        suffix = f"_{stat_name}"
        if base_metric.endswith(suffix):
            base_metric = base_metric[:-len(suffix)]
            break

    if (
        metric_key in LOWER_IS_BETTER
        or base_metric in LOWER_IS_BETTER
        or metric_key.endswith("_loss")
    ):
        return "better" if delta < 0 else "worse"

    if metric_key in HIGHER_IS_BETTER or base_metric in HIGHER_IS_BETTER:
        return "better" if delta > 0 else "worse"

    return "higher" if delta > 0 else "lower"


def summarize_numeric_values(values):
    values = [value for value in values if value is not None]
    if not values:
        return None

    return {
        "count": len(values),
        "mean": mean(values),
        "median": median(values),
        "min": min(values),
        "max": max(values),
        "last": values[-1],
    }


def summarize_csv_column(rows, column):
    return summarize_numeric_values([to_float(row.get(column)) for row in rows])


def summarize_metric_rows(rows):
    summaries = {}
    if not rows:
        return summaries

    for column in rows[0].keys():
        if column == "index":
            continue
        summary = summarize_csv_column(rows, column)
        if summary:
            summaries[column] = summary

    return summaries


def summarize_training_metrics(rows):
    if not rows:
        return {}

    summaries = {}
    loss_summary = summarize_csv_column(rows, "loss")
    if loss_summary:
        summaries["loss"] = loss_summary

    epochs = [to_float(row.get("epoch")) for row in rows]
    epochs = [epoch for epoch in epochs if epoch is not None]
    if epochs:
        summaries["epochs"] = {
            "count": len(set(epochs)),
            "min": min(epochs),
            "max": max(epochs),
        }

    return summaries


def summarize_resource_usage(rows):
    if not rows:
        return {}

    summaries = {}
    for column in [
        "elapsed_seconds",
        "cpu_percent",
        "ram_mb",
        "gpu_percent",
        "gpu_memory_mb",
        "gpu_peak_memory_mb",
    ]:
        summary = summarize_csv_column(rows, column)
        if summary:
            summaries[column] = summary

    return summaries


def flatten_config(value, prefix=""):
    if isinstance(value, dict):
        items = {}
        for key, child in value.items():
            child_prefix = f"{prefix}.{key}" if prefix else str(key)
            items.update(flatten_config(child, child_prefix))
        return items

    return {prefix: value}


def compare_config(baseline_config, candidate_config):
    baseline_flat = flatten_config(baseline_config)
    candidate_flat = flatten_config(candidate_config)
    keys = sorted(set(baseline_flat) | set(candidate_flat))

    differences = []
    for key in keys:
        baseline_value = baseline_flat.get(key, "<missing>")
        candidate_value = candidate_flat.get(key, "<missing>")
        if baseline_value != candidate_value:
            differences.append((key, baseline_value, candidate_value))

    return differences


def summarize_paired_metrics(baseline_rows, candidate_rows, top_samples):
    baseline_by_index = {row.get("index"): row for row in baseline_rows if row.get("index") is not None}
    candidate_by_index = {row.get("index"): row for row in candidate_rows if row.get("index") is not None}
    shared_indices = sorted(set(baseline_by_index) & set(candidate_by_index), key=sort_index)
    if not shared_indices:
        return {}

    metric_names = sorted(
        (set(baseline_rows[0].keys()) if baseline_rows else set())
        & (set(candidate_rows[0].keys()) if candidate_rows else set())
        - {"index"},
        key=metric_sort_key,
    )
    paired = {}

    for metric in metric_names:
        deltas = []
        sample_deltas = []

        for index in shared_indices:
            baseline_value = to_float(baseline_by_index[index].get(metric))
            candidate_value = to_float(candidate_by_index[index].get(metric))
            if baseline_value is None or candidate_value is None:
                continue

            delta = candidate_value - baseline_value
            deltas.append(delta)
            sample_deltas.append((index, baseline_value, candidate_value, delta))

        if not deltas:
            continue

        improved = sum(1 for delta in deltas if direction_for_metric(metric, delta) == "better")
        worsened = sum(1 for delta in deltas if direction_for_metric(metric, delta) == "worse")
        same = len(deltas) - improved - worsened

        paired[metric] = {
            "shared_count": len(deltas),
            "mean_delta": mean(deltas),
            "median_delta": median(deltas),
            "improved": improved,
            "worsened": worsened,
            "same": same,
            "best": sorted(sample_deltas, key=lambda item: signed_improvement(metric, item[3]), reverse=True)[:top_samples],
            "worst": sorted(sample_deltas, key=lambda item: signed_improvement(metric, item[3]))[:top_samples],
        }

    return paired


def sort_index(index):
    numeric_index = to_float(index)
    if numeric_index is None:
        return (1, str(index))
    return (0, numeric_index)


def signed_improvement(metric, delta):
    if metric.lower() in LOWER_IS_BETTER or metric.lower().endswith("_loss"):
        return -delta
    return delta


def resolve_run_dir(run_arg, runs_root):
    run_path = Path(run_arg)
    if run_path.is_dir():
        return run_path

    candidate = Path(runs_root) / run_arg
    if candidate.is_dir():
        return candidate

    raise FileNotFoundError(f"Run directory not found: {run_arg}")


def safe_filename_part(value):
    value = str(value).strip()
    return "".join(character if character.isalnum() else "_" for character in value).strip("_") or "NA"


def create_timestamped_output_path(output_dir, baseline=None, candidate=None):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if baseline is None or candidate is None:
        return output_dir / f"{timestamp}.md"

    baseline_code = safe_filename_part(pipeline_code_for_run(baseline))
    candidate_code = safe_filename_part(pipeline_code_for_run(candidate))
    return output_dir / f"{timestamp}_{baseline_code}_{candidate_code}.md"


def load_run(run_dir):
    test_metrics = read_csv_if_exists(run_dir / TEST_METRICS_FILENAME)
    test_resource = read_csv_if_exists(run_dir / TEST_RESOURCE_FILENAME)
    metric_role = "test" if test_metrics else "eval"
    resource_role = "test" if test_resource else "eval"
    if not test_metrics:
        test_metrics = read_csv_if_exists(run_dir / EVAL_METRICS_FILENAME)
    if not test_resource:
        test_resource = read_csv_if_exists(run_dir / EVAL_RESOURCE_FILENAME)

    return {
        "dir": run_dir,
        "id": run_dir.name,
        "summary": read_json_if_exists(run_dir / SUMMARY_FILENAME),
        "config": read_json_if_exists(run_dir / CONFIG_FILENAME),
        "train_metrics": read_csv_if_exists(run_dir / TRAIN_METRICS_FILENAME),
        "test_metrics": test_metrics,
        "metric_role": metric_role,
        "train_resource": read_csv_if_exists(run_dir / TRAIN_RESOURCE_FILENAME),
        "test_resource": test_resource,
        "resource_role": resource_role,
    }


def resolve_comparison_role(baseline, candidate, role_key, artifact_name):
    baseline_role = baseline[role_key]
    candidate_role = candidate[role_key]
    if baseline_role != candidate_role:
        raise ValueError(
            f"Cannot compare {artifact_name} from different roles: "
            f"baseline uses {baseline_role}, candidate uses {candidate_role}."
        )
    return baseline_role


def pipeline_code_for_run(run):
    summary_code = run["summary"].get("pipeline_code")
    if summary_code:
        return str(summary_code)

    if run["config"]:
        return get_pipeline_code(run["config"])

    run_id_parts = run["id"].split("_")
    if run_id_parts:
        candidate = run_id_parts[-1]
        if len(candidate) >= 7:
            return candidate

    return ""


def describe_pipeline_code(code):
    if len(code) < 7:
        return {
            "train_dataset": "n/a",
            "eval_dataset": "n/a",
            "preprocessing": "n/a",
            "model": "n/a",
            "postprocessing": "n/a",
        }

    train_code = code[0:2]
    eval_code = code[2:4]
    preprocessing_code = code[4]
    model_code = code[5]
    postprocessing_code = code[6]

    return {
        "train_dataset": DATASET_NAME_BY_CODE.get(train_code, f"unknown ({train_code})"),
        "eval_dataset": DATASET_NAME_BY_CODE.get(eval_code, f"unknown ({eval_code})"),
        "preprocessing": PREPROCESSING_NAME_BY_CODE.get(preprocessing_code, f"unknown ({preprocessing_code})"),
        "model": MODEL_NAME_BY_CODE.get(model_code, f"unknown ({model_code})"),
        "postprocessing": POSTPROCESSING_NAME_BY_CODE.get(postprocessing_code, f"unknown ({postprocessing_code})"),
    }


def summary_with_metric_fallback(summary, metric_stats, metric_role):
    enriched = dict(summary)

    for metric, stats in metric_stats.items():
        for stat_name in ["mean", "min", "max"]:
            key = f"{metric}_{stat_name}"
            role_key = f"{metric_role}_{key}"
            role_value = enriched.get(role_key)
            unscoped_value = enriched.pop(key, None)
            if role_value not in (None, ""):
                continue
            if unscoped_value not in (None, ""):
                enriched[role_key] = unscoped_value
            elif stats.get(stat_name) is not None:
                enriched[role_key] = stats[stat_name]

    for key in ("prediction_threshold", "threshold_selection_metric"):
        role_key = f"{metric_role}_{key}"
        unscoped_value = enriched.pop(key, None)
        if enriched.get(role_key) in (None, "") and unscoped_value not in (None, ""):
            enriched[role_key] = unscoped_value

    return enriched


def metric_rows_from_summary(
    baseline,
    candidate,
    baseline_test_stats=None,
    candidate_test_stats=None,
    metric_role="eval",
):
    baseline_summary = summary_with_metric_fallback(
        baseline["summary"],
        baseline_test_stats or {},
        metric_role,
    )
    candidate_summary = summary_with_metric_fallback(
        candidate["summary"],
        candidate_test_stats or {},
        metric_role,
    )
    keys = sorted(set(baseline_summary) | set(candidate_summary), key=metric_sort_key)
    rows = []

    for key in keys:
        baseline_value = to_float(baseline_summary.get(key))
        candidate_value = to_float(candidate_summary.get(key))
        if baseline_value is None and candidate_value is None:
            continue

        delta = None
        if baseline_value is not None and candidate_value is not None:
            delta = candidate_value - baseline_value

        rows.append({
            "metric": key,
            "baseline": baseline_value,
            "candidate": candidate_value,
            "delta": delta,
            "relative_delta": relative_delta(baseline_value, candidate_value),
            "direction": direction_for_metric(key, delta),
        })

    return rows


def metric_winner(metric, delta):
    direction = direction_for_metric(metric, delta)
    if direction == "better":
        return "candidate"
    if direction == "worse":
        return "baseline"
    if direction == "same":
        return "tie"
    return "unknown"


def heading_html(title, level=2, top_margin=36, font_size=18):
    return (
        f'<h{level} style="margin-top:{top_margin}px; margin-bottom:10px; '
        f'font-size:{font_size}px; font-weight:600;">'
        f'{html.escape(title)}</h{level}>'
    )


def append_heading(lines, title, level=2, top_margin=36, font_size=18):
    lines.append(heading_html(title, level, top_margin, font_size))
    lines.append("")


def append_vertical_gap(lines, line_count=2):
    for _ in range(line_count):
        lines.append("&#160;")
        lines.append("")


def append_table(lines, headers, rows):
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")


def render_metric_delta_table(lines, title, rows, intro_lines=None):
    if not rows:
        return

    append_heading(lines, title)
    if intro_lines:
        lines.extend(intro_lines)
        lines.append("")
    append_table(
        lines,
        ["Metric", "Baseline", "Candidate", "Delta", "Relative", "Result"],
        [
            [
                display_metric_name(row["metric"]),
                format_number(row["baseline"]),
                format_number(row["candidate"]),
                format_delta(row["delta"]),
                format_percent(row["relative_delta"]),
                row["direction"],
            ]
            for row in rows
        ],
    )


def metric_delta_table_html(title, rows, intro_lines=None):
    parts = [heading_html(title)]
    for intro_line in intro_lines or []:
        parts.append(f"<div>{html.escape(intro_line.removeprefix('- '))}</div>")
    parts.extend([
        '<table width="100%" border="1" cellspacing="0" cellpadding="4">',
        "<tr><th>Metric</th><th>Baseline</th><th>Candidate</th><th>Delta</th><th>Relative</th><th>Result</th></tr>",
    ])
    for row in rows:
        values = [
            display_metric_name(row["metric"]),
            format_number(row["baseline"]),
            format_number(row["candidate"]),
            format_delta(row["delta"]),
            format_percent(row["relative_delta"]),
            row["direction"],
        ]
        parts.append("<tr>" + "".join(
            f"<td>{html.escape(str(value))}</td>" for value in values
        ) + "</tr>")
    parts.append("</table>")
    return "\n".join(parts)


def render_metric_delta_pair(lines, left_section, right_section):
    append_vertical_gap(lines, 2)
    lines.append('<table width="100%" data-layout="two-column" cellspacing="0" cellpadding="0">')
    lines.append("<tr>")
    for index, (title, rows, intro_lines) in enumerate((left_section, right_section)):
        if index:
            lines.append('<td width="2%"></td>')
        lines.append('<td width="49%" valign="top">')
        lines.append(metric_delta_table_html(title, rows, intro_lines))
        lines.append("</td>")
    lines.append("</tr>")
    lines.append("</table>")
    lines.append("")


def summary_rows_for_named_stats(name, baseline_stats, candidate_stats, stat_names):
    rows = []
    for metric in sorted(
        set(baseline_stats) | set(candidate_stats),
        key=metric_sort_key,
    ):
        for stat_name in stat_names:
            baseline_value = baseline_stats.get(metric, {}).get(stat_name)
            candidate_value = candidate_stats.get(metric, {}).get(stat_name)
            if baseline_value is None and candidate_value is None:
                continue

            delta = None
            if baseline_value is not None and candidate_value is not None:
                delta = candidate_value - baseline_value

            direction_metric = metric if stat_name != "count" else f"{metric}_{stat_name}"
            rows.append({
                "metric": f"{name} {metric} {stat_name}",
                "baseline": baseline_value,
                "candidate": candidate_value,
                "delta": delta,
                "relative_delta": relative_delta(baseline_value, candidate_value),
                "direction": direction_for_metric(direction_metric, delta),
            })

    return rows


def render_config_diff(lines, differences, max_config_diffs):
    append_heading(lines, "Config differences")
    if not differences:
        lines.append("No config differences found.")
        lines.append("")
        return

    visible = differences[:max_config_diffs] if max_config_diffs > 0 else differences
    append_table(
        lines,
        ["Key", "Baseline", "Candidate"],
        [
            [key, json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)]
            for key, old, new in visible
        ],
    )

    hidden_count = len(differences) - len(visible)
    if hidden_count > 0:
        lines.append(f"{hidden_count} additional config differences hidden by --max-config-diffs.")
        lines.append("")


def render_run_code_legend(lines, baseline, candidate):
    rows = []
    for label, run in [("Baseline", baseline), ("Candidate", candidate)]:
        code = pipeline_code_for_run(run)
        decoded = describe_pipeline_code(code)
        rows.append([
            label,
            run["id"],
            code or "n/a",
            decoded["train_dataset"],
            decoded["eval_dataset"],
            decoded["preprocessing"],
            decoded["model"],
            decoded["postprocessing"],
        ])

    append_heading(lines, "Run code legend")
    append_table(
        lines,
        ["Run", "ID", "Code", "Train", "Eval", "Preprocess", "Model", "Postprocess"],
        rows,
    )


def render_paired_metrics(lines, paired_metrics, stage_label="Evaluation"):
    append_heading(lines, f"Paired {stage_label.lower()} samples")
    if not paired_metrics:
        lines.append(f"No paired {stage_label.lower()} samples could be compared.")
        lines.append("")
        return

    append_table(
        lines,
        ["Metric", "Shared", "Mean delta", "Median delta", "Improved", "Worsened", "Same"],
        [
            [
                metric,
                str(stats["shared_count"]),
                format_delta(stats["mean_delta"]),
                format_delta(stats["median_delta"]),
                str(stats["improved"]),
                str(stats["worsened"]),
                str(stats["same"]),
            ]
            for metric, stats in paired_metrics.items()
        ],
    )

    ordered_metrics = sorted(paired_metrics, key=metric_sort_key)
    detection_metrics = [metric for metric in ("tp", "fp", "fn") if metric in paired_metrics]
    quality_metrics = [metric for metric in ordered_metrics if metric not in detection_metrics]

    if quality_metrics:
        append_heading(
            lines,
            "Segmentation metric sample details",
        )
        render_paired_sample_grid(lines, paired_metrics, quality_metrics, "quality")
    if detection_metrics:
        append_heading(
            lines,
            "Detection count sample details",
        )
        render_paired_sample_grid(lines, paired_metrics, detection_metrics, "detection")


def paired_sample_card_html(metric, label, samples):
    parts = [
        heading_html(f"{metric} - {label}", level=4, top_margin=16, font_size=13),
        '<table width="100%" border="1" cellspacing="0" cellpadding="4">',
        "<tr><th>Index</th><th>Baseline</th><th>Candidate</th><th>Delta</th></tr>",
    ]
    for index, baseline_value, candidate_value, delta in samples:
        values = [
            str(index),
            format_number(baseline_value),
            format_number(candidate_value),
            format_delta(delta),
        ]
        parts.append("<tr>" + "".join(
            f"<td>{html.escape(value)}</td>" for value in values
        ) + "</tr>")
    parts.append("</table>")
    return "\n".join(parts)


def render_paired_sample_grid(lines, paired_metrics, metrics, group_name):
    lines.append(
        f'<table width="100%" data-layout="metric-grid" data-group="{group_name}" '
        'cellspacing="16" cellpadding="0">'
    )
    for start in range(0, len(metrics), 3):
        metric_group = metrics[start:start + 3]
        for label, key in (("Largest improvements", "best"), ("Largest regressions", "worst")):
            lines.append("<tr>")
            for index, metric in enumerate(metric_group):
                if index:
                    lines.append('<td width="2%"></td>')
                lines.append('<td width="32%" valign="top">')
                samples = paired_metrics[metric][key]
                if samples:
                    lines.append(paired_sample_card_html(metric, label, samples))
                lines.append("</td>")
            for index in range(len(metric_group), 3):
                if index:
                    lines.append('<td width="2%"></td>')
                lines.append('<td width="32%"></td>')
            lines.append("</tr>")
    lines.append("</table>")
    lines.append("")


def render_overall_assessment(lines, summary_rows, baseline, candidate):
    rows_by_metric = {row["metric"]: row for row in summary_rows}
    considered = []
    for metric in KEY_METRICS:
        row = rows_by_metric.get(metric)
        if row is None:
            row = rows_by_metric.get(f"test_{metric}")
        if row is None:
            row = rows_by_metric.get(f"eval_{metric}")
        if row is not None:
            considered.append(row)

    append_heading(lines, "Overall assessment")
    if not considered:
        lines.append("No overall assessment could be created because the key summary metrics are missing.")
        lines.append("")
        return

    candidate_wins = sum(1 for row in considered if metric_winner(row["metric"], row["delta"]) == "candidate")
    baseline_wins = sum(1 for row in considered if metric_winner(row["metric"], row["delta"]) == "baseline")
    ties = sum(1 for row in considered if metric_winner(row["metric"], row["delta"]) == "tie")

    metric_parts = []
    for row in considered:
        winner = metric_winner(row["metric"], row["delta"])
        if winner == "candidate":
            result = "candidate is better"
        elif winner == "baseline":
            result = "baseline is better"
        elif winner == "tie":
            result = "same"
        else:
            result = "not assessed"

        metric_parts.append(
            f"- `{display_metric_name(row['metric'])}`: baseline {format_number(row['baseline'])}, "
            f"candidate {format_number(row['candidate'])}, delta {format_delta(row['delta'])} "
            f"({format_percent(row['relative_delta'])}) -> {result}"
        )

    if candidate_wins > baseline_wins:
        verdict = (
            f"Based on the selected key metrics, the candidate run (`{candidate['id']}`) "
            f"is better overall than the baseline run (`{baseline['id']}`)."
        )
    elif baseline_wins > candidate_wins:
        verdict = (
            f"Based on the selected key metrics, the baseline run (`{baseline['id']}`) "
            f"is better overall than the candidate run (`{candidate['id']}`)."
        )
    else:
        verdict = (
            "Based on the selected key metrics, there is no clear overall winner between the two runs."
        )

    lines.append(verdict)
    lines.append("")
    lines.append(
        f"This automatic assessment uses {len(considered)} key metrics: "
        + ", ".join(f"`{display_metric_name(row['metric'])}`" for row in considered)
        + "."
    )
    lines.append(f"Candidate wins: {candidate_wins}, baseline wins: {baseline_wins}, ties: {ties}.")
    lines.append("")
    lines.extend(metric_parts)
    lines.append("")


def render_report(baseline, candidate, args):
    metric_role = resolve_comparison_role(
        baseline,
        candidate,
        "metric_role",
        "metric CSV files",
    )
    resource_role = resolve_comparison_role(
        baseline,
        candidate,
        "resource_role",
        "resource CSV files",
    )
    metric_stage_label = "Test" if metric_role == "test" else "Evaluation"
    resource_stage_label = "Test" if resource_role == "test" else "Eval"

    baseline_test = summarize_metric_rows(baseline["test_metrics"])
    candidate_test = summarize_metric_rows(candidate["test_metrics"])
    baseline_train = summarize_training_metrics(baseline["train_metrics"])
    candidate_train = summarize_training_metrics(candidate["train_metrics"])
    baseline_train_resource = summarize_resource_usage(baseline["train_resource"])
    candidate_train_resource = summarize_resource_usage(candidate["train_resource"])
    baseline_test_resource = summarize_resource_usage(baseline["test_resource"])
    candidate_test_resource = summarize_resource_usage(candidate["test_resource"])
    config_diffs = compare_config(baseline["config"], candidate["config"])
    paired_test = summarize_paired_metrics(baseline["test_metrics"], candidate["test_metrics"], args.top_samples)

    lines = [
        "# Run comparison",
        "",
        f"- Baseline: `{os.path.normpath(str(baseline['dir']))}`",
        f"- Candidate: `{os.path.normpath(str(candidate['dir']))}`",
        "",
    ]

    summary_rows = metric_rows_from_summary(
        baseline,
        candidate,
        baseline_test_stats=baseline_test,
        candidate_test_stats=candidate_test,
        metric_role=metric_role,
    )

    render_run_code_legend(lines, baseline, candidate)
    render_config_diff(lines, config_diffs, args.max_config_diffs)
    render_metric_delta_table(lines, "Summary metrics", summary_rows)
    render_metric_delta_table(
        lines,
        f"{metric_stage_label} CSV statistics",
        summary_rows_for_named_stats(
            metric_role,
            baseline_test,
            candidate_test,
            ["mean", "median", "min", "max"],
        ),
        [
            f"- Baseline {metric_role} samples: {len(baseline['test_metrics'])}",
            f"- Candidate {metric_role} samples: {len(candidate['test_metrics'])}",
        ],
    )
    render_metric_delta_table(
        lines,
        "Training CSV statistics",
        summary_rows_for_named_stats("train", baseline_train, candidate_train, ["count", "mean", "median", "min", "max", "last"]),
    )
    render_metric_delta_pair(
        lines,
        (
            "Train resource statistics",
            summary_rows_for_named_stats("train resource", baseline_train_resource, candidate_train_resource, ["mean", "max", "last"]),
            None,
        ),
        (
            f"{resource_stage_label} resource statistics",
            summary_rows_for_named_stats(f"{resource_role} resource", baseline_test_resource, candidate_test_resource, ["mean", "max", "last"]),
            None,
        ),
    )
    render_paired_metrics(lines, paired_test, metric_stage_label)
    render_overall_assessment(lines, summary_rows, baseline, candidate)
    append_vertical_gap(lines, 2)

    return "\n".join(lines).rstrip() + "\n"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare two training/evaluation run directories."
    )
    parser.add_argument("baseline", help="Baseline run directory path or run ID.")
    parser.add_argument("candidate", help="Candidate run directory path or run ID.")
    parser.add_argument(
        "--runs-root",
        default=DEFAULT_RUNS_ROOT,
        help="Directory containing run folders. Used when a run ID is passed.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional path for a Markdown report. Defaults to a timestamped file under generated_files/compared_runs.",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_COMPARISONS_ROOT,
        help="Directory for timestamped comparison reports when --output is not set.",
    )
    parser.add_argument(
        "--print",
        action="store_true",
        help="Also print the Markdown report to standard output.",
    )
    parser.add_argument(
        "--top-samples",
        type=int,
        default=5,
        help="Number of largest per-sample improvements/regressions to show per metric.",
    )
    parser.add_argument(
        "--max-config-diffs",
        type=int,
        default=50,
        help="Maximum number of config differences to show. Use 0 to show all.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        baseline_dir = resolve_run_dir(args.baseline, args.runs_root)
        candidate_dir = resolve_run_dir(args.candidate, args.runs_root)
    except FileNotFoundError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    baseline = load_run(baseline_dir)
    candidate = load_run(candidate_dir)
    try:
        report = render_report(baseline, candidate, args)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output) if args.output else create_timestamped_output_path(
        args.output_dir,
        baseline,
        candidate,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")

    print(f"Created comparison report: {os.path.normpath(output_path)}")

    if args.print:
        print()
        print(report)


if __name__ == "__main__":
    main()
