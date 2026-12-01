"""Elapsed time and remaining-time estimates for one progress row."""

import time


def format_duration(seconds):
    seconds = max(0, int(seconds))
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    if hours:
        return f"{hours}h {minutes}m {seconds}s"
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


class ProgressTiming:
    def __init__(self):
        self.started_at = None
        self.finished_elapsed = None
        self.fraction = 0.0
        self.completed = False

    def start(self, elapsed=0.0):
        self.started_at = time.monotonic() - elapsed
        self.finished_elapsed = None
        self.fraction = 0.0
        self.completed = False

    def update(self, fraction, elapsed=None):
        if self.started_at is None:
            self.start(elapsed or 0.0)
        elif elapsed is not None:
            self.started_at = time.monotonic() - elapsed
        self.fraction = max(0.0, min(1.0, fraction))

    def finish(self, completed=True):
        if self.started_at is not None and self.finished_elapsed is None:
            self.finished_elapsed = max(0.0, time.monotonic() - self.started_at)
            self.completed = completed

    def snapshot(self):
        if self.started_at is None:
            return {"elapsedTime": "--", "estimatedTime": "--"}
        elapsed = self.finished_elapsed
        if elapsed is None:
            elapsed = max(0.0, time.monotonic() - self.started_at)
        if self.completed:
            estimate = "0s"
        elif self.finished_elapsed is not None:
            estimate = "--"
        elif self.fraction > 0:
            estimate = "~ " + format_duration(elapsed * (1 - self.fraction) / self.fraction)
        else:
            estimate = "Calculating..."
        return {"elapsedTime": format_duration(elapsed), "estimatedTime": estimate}
