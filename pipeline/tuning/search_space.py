from dataclasses import dataclass
from itertools import product
from typing import Any, Dict, Iterator, Mapping, Sequence


@dataclass(frozen=True)
class SearchSpace:
    """Finite parameter space usable by model-specific tuning strategies."""

    parameters: Mapping[str, Sequence[Any]]

    def candidates(self) -> Iterator[Dict[str, Any]]:
        names = tuple(self.parameters)
        values = (self.parameters[name] for name in names)
        for combination in product(*values):
            yield dict(zip(names, combination))
