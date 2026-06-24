import csv
import os


def append_csv_rows(rows, path, fieldnames):
    if not rows:
        return

    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_header = not os.path.exists(path)

    with open(path, "a", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

        if write_header:
            writer.writeheader()

        writer.writerows(rows)


def append_train_metric_rows(rows, path):
    append_csv_rows(rows, path, ["index", "epoch", "loss"])


def append_eval_metric_rows(rows, path):
    if not rows:
        return

    fieldnames = ["index"] + [
        name
        for name in rows[0].keys()
        if name != "index"
    ]
    append_csv_rows(rows, path, fieldnames)


def append_threshold_search_rows(rows, path, metric_names):
    append_csv_rows(rows, path, ["threshold"] + [f"{name}_mean" for name in metric_names])
