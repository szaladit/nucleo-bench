import csv
import os


def append_metric_rows(rows, path):
    if not rows:
        return

    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_header = not os.path.exists(path)

    with open(path, "a", newline="") as csv_file:
        fieldnames = ["stage", "split", "epoch", "step", "metric", "value"]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

        if write_header:
            writer.writeheader()

        writer.writerows(rows)
