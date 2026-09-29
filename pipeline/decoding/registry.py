from pipeline.decoding.distance_unet import DistanceUNetDecoder
from pipeline.decoding.cellpose import CellposeDecoder
from pipeline.decoding.cellvit import CellViTDecoder
from pipeline.decoding.hovernet import HoVerNetDecoder
from pipeline.decoding.stardist import StarDistDecoder
from pipeline.decoding.unet import UNetDecoder


DECODER_REGISTRY = {
    "unet": UNetDecoder,
    "cellpose": CellposeDecoder,
    "cellvit": CellViTDecoder,
    "distance_unet": DistanceUNetDecoder,
    "hovernet": HoVerNetDecoder,
    "stardist": StarDistDecoder,
}


def get_available_decoder_names():
    return sorted(DECODER_REGISTRY)


def create_decoder(model_or_config):
    from models.model_factory import get_model_definition

    decoder_name = get_model_definition(model_or_config).decoder_name
    try:
        return DECODER_REGISTRY[decoder_name]()
    except KeyError as error:
        available = ", ".join(get_available_decoder_names())
        raise ValueError(
            f"Unknown decoder: {decoder_name}. Available: {available}"
        ) from error
