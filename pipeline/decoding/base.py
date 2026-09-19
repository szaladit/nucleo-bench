from abc import ABC, abstractmethod

from pipeline.contracts import DecodedPredictionArtifact, RawPredictionArtifact


class Decoder(ABC):
    """Converts a model-native raw output into the common prediction contract."""

    name = "base"

    @abstractmethod
    def decode(self, artifact: RawPredictionArtifact) -> DecodedPredictionArtifact:
        raise NotImplementedError
