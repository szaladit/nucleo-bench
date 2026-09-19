from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class CandidateScore:
    parameters: Dict[str, Any]
    score: float
    details: Dict[str, Any]
