import json
import os
import tempfile
import unittest

from config.sys_config import MAX_EXPERIMENT_QUEUE_SIZE
from pipeline.queueing import (
    ExperimentQueue,
    ExperimentQueueExecutionError,
    ExperimentSpec,
    load_queue_status,
)
from tools.run_queue import build_queue, resolve_queue_config_path


class RecordingRunner:
    received_configs = []

    def __init__(self, config):
        self.config = config
        self.output_paths = {"run_dir": f"run_{len(self.received_configs) + 1}"}

    def run(self):
        self.received_configs.append(self.config)
        self.config["epochs"] = -1


class FailingRunner(RecordingRunner):
    def run(self):
        super().run()
        raise RuntimeError("intentional failure")


class ExperimentQueueTests(unittest.TestCase):
    def setUp(self):
        RecordingRunner.received_configs = []

    def test_queue_rejects_runs_above_configured_limit(self):
        experiments = [
            ExperimentSpec(name=f"Run {index}", config={"epochs": index})
            for index in range(MAX_EXPERIMENT_QUEUE_SIZE)
        ]
        queue = ExperimentQueue("Test queue", experiments)

        with self.assertRaisesRegex(ValueError, f"at most {MAX_EXPERIMENT_QUEUE_SIZE}"):
            queue.add(ExperimentSpec(name="Overflow", config={"epochs": 1}))

    def test_bare_queue_config_name_uses_generated_queue_config_folder(self):
        path = resolve_queue_config_path("baseline")

        self.assertEqual(
            path.as_posix(),
            "generated_files/queues/config/baseline.json",
        )

    def test_multiple_saved_configs_build_one_ordered_queue(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = []
            for name, epochs in (("config1", 3), ("config2", 7), ("config3", 11)):
                path = os.path.join(temp_dir, f"{name}.json")
                with open(path, "w", encoding="utf-8") as output_file:
                    json.dump({"epochs": epochs, "mode": ["all"]}, output_file)
                paths.append(path)

            queue = build_queue(paths)

        self.assertEqual(
            [experiment.name for experiment in queue.experiments],
            ["config1", "config2", "config3"],
        )
        self.assertEqual(
            [experiment.config["epochs"] for experiment in queue.experiments],
            [3, 7, 11],
        )

    def test_queue_round_trip_preserves_order_and_complete_configs(self):
        queue = ExperimentQueue(
            "Comparison",
            [
                ExperimentSpec("Baseline", {"epochs": 10, "augmentation": False}),
                ExperimentSpec("Augmented", {"epochs": 20, "augmentation": True}),
            ],
            stop_on_error=False,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "queue.json")
            queue.save(path)
            loaded = ExperimentQueue.load(path)

        self.assertEqual([item.name for item in loaded.experiments], ["Baseline", "Augmented"])
        self.assertEqual([item.config["epochs"] for item in loaded.experiments], [10, 20])
        self.assertFalse(loaded.stop_on_error)

    def test_queue_runs_sequentially_without_changing_saved_training_budgets(self):
        queue = ExperimentQueue(
            "Budget controlled by user",
            [
                ExperimentSpec("Short", {"epochs": 3}),
                ExperimentSpec("Long", {"epochs": 11}),
            ],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            result = queue.run(runner_factory=RecordingRunner, output_root=temp_dir)
            with open(os.path.join(result.queue_dir, "queue.json"), encoding="utf-8") as queue_file:
                saved_queue = json.load(queue_file)
            restored_result = load_queue_status(os.path.join(result.queue_dir, "status.json"))

        self.assertEqual(result.status, "completed")
        self.assertEqual([config["epochs"] for config in RecordingRunner.received_configs], [-1, -1])
        self.assertEqual([run["config"]["epochs"] for run in saved_queue["runs"]], [3, 11])
        self.assertEqual([run.status for run in result.runs], ["completed", "completed"])
        self.assertEqual(restored_result.to_dict(), result.to_dict())

    def test_stop_on_error_records_failure_and_skips_remaining_runs(self):
        queue = ExperimentQueue(
            "Failing queue",
            [ExperimentSpec("Fails", {"epochs": 1}), ExperimentSpec("Skipped", {"epochs": 2})],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(ExperimentQueueExecutionError) as context:
                queue.run(runner_factory=FailingRunner, output_root=temp_dir)
            result = context.exception.result
            with open(os.path.join(result.queue_dir, "status.json"), encoding="utf-8") as status_file:
                status = json.load(status_file)

        self.assertEqual(status["status"], "failed")
        self.assertEqual([run["status"] for run in status["runs"]], ["failed", "skipped"])


if __name__ == "__main__":
    unittest.main()
