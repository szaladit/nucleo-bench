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

    def get_radial_distances(self, prediction):
        if isinstance(prediction, dict):
            return prediction.get("radial_distances")
        return None

    def get_hover_map(self, prediction):
        if isinstance(prediction, dict):
            return prediction.get("hover_map")
        return None

    def get_flow_map(self, prediction):
        if isinstance(prediction, dict):
            return prediction.get("flow_map")
        return None

    def get_nuclei_type_logits(self, prediction):
        if isinstance(prediction, dict):
            return prediction.get("nuclei_type_logits")
        return None


DEFAULT_OUTPUT_ADAPTER = ModelOutputAdapter()
