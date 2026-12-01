import unittest
from unittest.mock import patch

from gui.backend.progress_timing import ProgressTiming


class ProgressTimingTests(unittest.TestCase):
    def test_waiting_has_no_time_estimates(self):
        self.assertEqual(ProgressTiming().snapshot(), {"elapsedTime": "--", "estimatedTime": "--"})

    def test_remaining_time_updates_without_new_progress_events(self):
        timing = ProgressTiming()
        with patch("gui.backend.progress_timing.time.monotonic", return_value=100):
            timing.start()
            self.assertEqual(timing.snapshot()["estimatedTime"], "Calculating...")
        with patch("gui.backend.progress_timing.time.monotonic", return_value=110):
            timing.update(0.25)
            self.assertEqual(timing.snapshot(), {"elapsedTime": "10s", "estimatedTime": "~ 30s"})
        with patch("gui.backend.progress_timing.time.monotonic", return_value=120):
            self.assertEqual(timing.snapshot(), {"elapsedTime": "20s", "estimatedTime": "~ 1m 0s"})

    def test_completion_and_stop_freeze_elapsed_time(self):
        for completed, expected in ((True, "0s"), (False, "--")):
            timing = ProgressTiming()
            with patch("gui.backend.progress_timing.time.monotonic", return_value=100):
                timing.start()
            with patch("gui.backend.progress_timing.time.monotonic", return_value=110):
                timing.finish(completed)
            with patch("gui.backend.progress_timing.time.monotonic", return_value=150):
                self.assertEqual(timing.snapshot(), {"elapsedTime": "10s", "estimatedTime": expected})

    def test_new_operation_resets_the_previous_elapsed_time(self):
        timing = ProgressTiming()
        with patch("gui.backend.progress_timing.time.monotonic", return_value=100):
            timing.update(0.5, elapsed=20)
            self.assertEqual(timing.snapshot()["elapsedTime"], "20s")
        with patch("gui.backend.progress_timing.time.monotonic", return_value=110):
            timing.start()
            timing.update(0.1, elapsed=2)
            self.assertEqual(timing.snapshot(), {"elapsedTime": "2s", "estimatedTime": "~ 18s"})
