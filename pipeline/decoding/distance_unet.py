from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding.unet import UNetDecoder, sigmoid


class DistanceUNetDecoder(UNetDecoder):
    name = "distance_unet"

    def decode(self, artifact):
        return DecodedPredictionArtifact(
            index=artifact.index,
            probability_map=sigmoid(artifact.outputs["nuclei_logits"]),
            distance_map=sigmoid(artifact.outputs["distance_logits"]),
            metadata=dict(artifact.metadata),
        )
