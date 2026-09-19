import numpy as np

from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.base import Decoder


def sigmoid(values):
    values = np.clip(np.asarray(values), -80.0, 80.0)
    return 1.0 / (1.0 + np.exp(-values))


class UNetDecoder(Decoder):
    name = "unet"

    def decode(self, artifact):
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            metadata=dict(artifact.metadata),
        )
