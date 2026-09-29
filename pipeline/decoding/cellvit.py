import numpy as np

from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.base import Decoder
from pipeline.decoding.unet import sigmoid


def _softmax(values, axis=0):
    values = np.asarray(values, dtype=np.float32)
    values = values - np.max(values, axis=axis, keepdims=True)
    exponentials = np.exp(values)
    return exponentials / np.sum(exponentials, axis=axis, keepdims=True)


class CellViTDecoder(Decoder):
    name = "cellvit"

    def decode(self, artifact):
        hover_map = np.moveaxis(
            np.asarray(artifact.outputs["hover_map"], dtype=np.float32),
            0,
            -1,
        )
        nuclei_type_map = np.moveaxis(
            _softmax(artifact.outputs["nuclei_type_logits"], axis=0),
            0,
            -1,
        )
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            hover_map=hover_map,
            nuclei_type_map=nuclei_type_map,
            metadata=dict(artifact.metadata),
        )
