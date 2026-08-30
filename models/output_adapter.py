class ModelOutputAdapter:
    """Normalizes model-specific outputs for downstream pipeline stages."""

    def get_nuclei_logits(self, prediction):
        if isinstance(prediction, dict):
            return prediction["nuclei_logits"]
        return prediction

    def get_distance_logits(self, prediction):
        if isinstance(prediction, dict):
            return prediction.get("distance_logits")
        return None


DEFAULT_OUTPUT_ADAPTER = ModelOutputAdapter()

