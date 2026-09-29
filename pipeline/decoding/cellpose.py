import numpy as np

from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.base import Decoder
from pipeline.decoding.unet import sigmoid


class CellposeDecoder(Decoder):
    name = "cellpose"

    def decode(self, artifact):
        flow_map = np.moveaxis(
            np.asarray(artifact.outputs["flow_map"], dtype=np.float32),
            0,
            -1,
        )
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            flow_map=flow_map,
            metadata=dict(artifact.metadata),
        )
