import numpy as np

from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.base import Decoder
from pipeline.decoding.unet import sigmoid


class StarDistDecoder(Decoder):
    name = "stardist"

    def decode(self, artifact):
        radial_distances = np.maximum(
            np.moveaxis(np.asarray(artifact.outputs["radial_distances"]), 0, -1),
            1e-3,
        )
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            star_distances=radial_distances,
            metadata=dict(artifact.metadata),
        )
