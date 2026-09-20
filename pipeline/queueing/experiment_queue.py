from copy import deepcopy
from datetime import datetime
import json
import os
from pathlib import Path
from uuid import uuid4

from config.sys_config import (
    EXPERIMENT_QUEUE_DEFINITION_FILENAME,
    EXPERIMENT_QUEUE_STATUS_FILENAME,
    MAX_EXPERIMENT_QUEUE_SIZE,
    QUEUES_ROOT,
)
from pipeline.queueing.contracts import ExperimentSpec, QueueExecutionResult, QueueRunState
from usecases.train_eval import TrainEvaluationUseCase


QUEUE_SCHEMA_VERSION = 1


def _now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _new_queue_id():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{uuid4().hex[:6]}"


def _write_json_atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f"{path.name}.tmp")
    with temporary_path.open("w", encoding="utf-8") as output_file:
        json.dump(data, output_file, indent=4, default=float)
        output_file.write("\n")
    os.replace(temporary_path, path)


class ExperimentQueueExecutionError(RuntimeError):
    """Raised after a failed run has been recorded in queue status.json."""

    def __init__(self, message, result):
        super().__init__(message)
        self.result = result


def load_queue_status(path):
    """Load persisted queue state for CLI or GUI restoration."""
    with Path(path).open(encoding="utf-8") as input_file:
        return QueueExecutionResult.from_dict(json.load(input_file))


class ExperimentQueue:
    """A GUI-independent sequential queue bounded by the configured run limit."""

    def __init__(self, name, experiments=None, stop_on_error=True):
        self.name = str(name).strip()
        if not self.name:
            raise ValueError("Queue name cannot be empty.")
        self.stop_on_error = bool(stop_on_error)
        self._experiments = []
        for experiment in experiments or []:
            self.add(experiment)

    @property
    def experiments(self):
        return tuple(self._experiments)

    def add(self, experiment):
        if len(self._experiments) >= MAX_EXPERIMENT_QUEUE_SIZE:
            raise ValueError(
                f"An experiment queue can contain at most {MAX_EXPERIMENT_QUEUE_SIZE} runs."
            )
        if isinstance(experiment, dict):
            experiment = ExperimentSpec.from_dict(experiment)
        if not isinstance(experiment, ExperimentSpec):
            raise TypeError("Queue items must be ExperimentSpec instances.")
        if any(item.experiment_id == experiment.experiment_id for item in self._experiments):
            raise ValueError(f"Duplicate experiment ID: {experiment.experiment_id}")
        self._experiments.append(experiment)
        return experiment

    def remove(self, experiment_id):
        index = self._find_index(experiment_id)
        return self._experiments.pop(index)

    def move(self, experiment_id, new_index):
        if not isinstance(new_index, int):
            raise TypeError("Queue position must be an integer.")
        if new_index < 0 or new_index >= len(self._experiments):
            raise IndexError("Queue position is out of range.")
        experiment = self._experiments.pop(self._find_index(experiment_id))
        self._experiments.insert(new_index, experiment)

    def _find_index(self, experiment_id):
        for index, experiment in enumerate(self._experiments):
            if experiment.experiment_id == experiment_id:
                return index
        raise KeyError(f"Unknown experiment ID: {experiment_id}")

    def to_dict(self):
        return {
            "schema_version": QUEUE_SCHEMA_VERSION,
            "name": self.name,
            "stop_on_error": self.stop_on_error,
            "runs": [experiment.to_dict() for experiment in self._experiments],
        }

    def save(self, path):
        _write_json_atomic(path, self.to_dict())

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Queue definition must be a JSON object.")
        schema_version = data.get("schema_version", QUEUE_SCHEMA_VERSION)
        if schema_version != QUEUE_SCHEMA_VERSION:
            raise ValueError(f"Unsupported queue schema version: {schema_version}")
        runs = data.get("runs")
        if not isinstance(runs, list):
            raise TypeError("Queue definition must contain a 'runs' list.")
        return cls(
            name=data.get("name", ""),
            stop_on_error=data.get("stop_on_error", True),
            experiments=[ExperimentSpec.from_dict(item) for item in runs],
        )

    @classmethod
    def load(cls, path):
        with Path(path).open(encoding="utf-8") as input_file:
            return cls.from_dict(json.load(input_file))

    def run(self, runner_factory=TrainEvaluationUseCase, output_root=QUEUES_ROOT, event_callback=None):
        enabled_experiments = [item for item in self._experiments if item.enabled]
        if not enabled_experiments:
            raise ValueError("The queue has no enabled runs.")

        queue_id = _new_queue_id()
        queue_dir = Path(output_root) / queue_id
        queue_dir.mkdir(parents=True, exist_ok=False)
        self.save(queue_dir / EXPERIMENT_QUEUE_DEFINITION_FILENAME)

        states = [
            QueueRunState(
                experiment_id=item.experiment_id,
                name=item.name,
                status="queued" if item.enabled else "disabled",
            )
            for item in self._experiments
        ]
        result = QueueExecutionResult(
            queue_id=queue_id,
            name=self.name,
            status="running",
            queue_dir=str(queue_dir),
            runs=states,
            started_at=_now_iso(),
        )
        status_path = queue_dir / EXPERIMENT_QUEUE_STATUS_FILENAME
        self._persist_and_emit(result, status_path, event_callback, "queue_started")

        had_error = False
        for experiment, state in zip(self._experiments, states):
            if not experiment.enabled:
                continue
            state.status = "running"
            state.started_at = _now_iso()
            self._persist_and_emit(result, status_path, event_callback, "run_started", state)
            try:
                # deepcopy guarantees that neither PipelineRunner nor a future GUI worker
                # can modify the configuration stored in the queue definition.
                runner = runner_factory(deepcopy(experiment.config))
                state.run_dir = str(runner.output_paths.get("run_dir", ""))
                self._persist_and_emit(result, status_path, event_callback, "run_created", state)
                runner.run()
            except Exception as error:
                had_error = True
                state.status = "failed"
                state.error = f"{type(error).__name__}: {error}"
                state.finished_at = _now_iso()
                self._persist_and_emit(result, status_path, event_callback, "run_failed", state)
                if self.stop_on_error:
                    for remaining_state in states:
                        if remaining_state.status == "queued":
                            remaining_state.status = "skipped"
                    result.status = "failed"
                    result.finished_at = _now_iso()
                    self._persist_and_emit(result, status_path, event_callback, "queue_failed")
                    raise ExperimentQueueExecutionError(
                        f"Experiment '{experiment.name}' failed.", result
                    ) from error
            else:
                state.status = "completed"
                state.finished_at = _now_iso()
                self._persist_and_emit(result, status_path, event_callback, "run_completed", state)

        result.status = "completed_with_errors" if had_error else "completed"
        result.finished_at = _now_iso()
        self._persist_and_emit(result, status_path, event_callback, "queue_completed")
        return result

    @staticmethod
    def _persist_and_emit(result, status_path, event_callback, event_name, run_state=None):
        _write_json_atomic(status_path, result.to_dict())
        if event_callback is not None:
            event_callback({
                "event": event_name,
                "queue": result.to_dict(),
                "run": run_state.to_dict() if run_state else None,
            })
