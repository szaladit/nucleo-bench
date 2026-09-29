import numpy as np

from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.base import Decoder
from pipeline.decoding.unet import sigmoid


class HoVerNetDecoder(Decoder):
    name = "hovernet"

    def decode(self, artifact):
        hover_map = np.moveaxis(
            np.asarray(artifact.outputs["hover_map"], dtype=np.float32),
            0,
            -1,
        )
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            hover_map=hover_map,
            metadata=dict(artifact.metadata),
        )
