from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Dict, List
from uuid import uuid4


def _new_experiment_id():
    return uuid4().hex[:12]


@dataclass
class ExperimentSpec:
    """One immutable-in-practice user-configured pipeline run."""

    name: str
    config: Dict[str, Any]
    experiment_id: str = field(default_factory=_new_experiment_id)
    enabled: bool = True

    def __post_init__(self):
        self.name = str(self.name).strip()
        self.experiment_id = str(self.experiment_id).strip()
        if not self.name:
            raise ValueError("Experiment name cannot be empty.")
        if not self.experiment_id:
            raise ValueError("Experiment ID cannot be empty.")
        if not isinstance(self.config, dict):
            raise TypeError("Experiment config must be a dictionary.")
        self.config = deepcopy(self.config)

    def to_dict(self):
        return {
            "id": self.experiment_id,
            "name": self.name,
            "enabled": self.enabled,
            "config": deepcopy(self.config),
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Each experiment must be a JSON object.")
        return cls(
            experiment_id=data.get("id") or _new_experiment_id(),
            name=data.get("name", ""),
            enabled=bool(data.get("enabled", True)),
            config=data.get("config"),
        )


@dataclass
class QueueRunState:
    experiment_id: str
    name: str
    status: str = "queued"
    run_dir: str = ""
    started_at: str = ""
    finished_at: str = ""
    error: str = ""

    def to_dict(self):
        return {
            "id": self.experiment_id,
            "name": self.name,
            "status": self.status,
            "run_dir": self.run_dir,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Queue run state must be a JSON object.")
        return cls(
            experiment_id=data.get("id", ""),
            name=data.get("name", ""),
            status=data.get("status", "queued"),
            run_dir=data.get("run_dir", ""),
            started_at=data.get("started_at", ""),
            finished_at=data.get("finished_at", ""),
            error=data.get("error", ""),
        )


@dataclass
class QueueExecutionResult:
    queue_id: str
    name: str
    status: str
    queue_dir: str
    runs: List[QueueRunState]
    started_at: str
    finished_at: str = ""

    def to_dict(self):
        return {
            "queue_id": self.queue_id,
            "name": self.name,
            "status": self.status,
            "queue_dir": self.queue_dir,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "runs": [run.to_dict() for run in self.runs],
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Queue status must be a JSON object.")
        runs = data.get("runs")
        if not isinstance(runs, list):
            raise TypeError("Queue status must contain a 'runs' list.")
        return cls(
            queue_id=data.get("queue_id", ""),
            name=data.get("name", ""),
            status=data.get("status", ""),
            queue_dir=data.get("queue_dir", ""),
            started_at=data.get("started_at", ""),
            finished_at=data.get("finished_at", ""),
            runs=[QueueRunState.from_dict(run) for run in runs],
        )
