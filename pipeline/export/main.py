import os

import numpy as np
from PIL import Image

from pipeline.export.masks import save_instance_mask, save_scalar_map, save_semantic_mask
from pipeline.export.metadata import save_json
from pipeline.export.overlays import (
    colorize_instance_mask,
    overlay_instance_mask,
    overlay_semantic_mask,
)


def count_instances(instance_mask):
    return int(np.count_nonzero(np.unique(instance_mask)))


def save_prediction_outputs(output_dir, stem, image, decoded, segmentation, metadata):
    output_paths = {
        "semantic_mask": output_dir / "semantic_masks" / f"{stem}.png",
        "instance_mask": output_dir / "instance_masks" / f"{stem}.png",
        "overlay": output_dir / "overlays" / f"{stem}.png",
        "instance_overlay": output_dir / "instance_overlays" / f"{stem}.png",
        "probability_map": output_dir / "probability_maps" / f"{stem}.png",
        "metadata": output_dir / "metadata" / f"{stem}.json",
        "instance_preview": output_dir / "instance_previews" / f"{stem}.png",
    }
    if decoded.distance_map is not None:
        output_paths["distance_map"] = output_dir / "distance_maps" / f"{stem}.png"
    if decoded.hover_map is not None:
        output_paths["horizontal_map"] = output_dir / "horizontal_maps" / f"{stem}.png"
        output_paths["vertical_map"] = output_dir / "vertical_maps" / f"{stem}.png"
    if decoded.flow_map is not None:
        output_paths["flow_y_map"] = output_dir / "flow_y_maps" / f"{stem}.png"
        output_paths["flow_x_map"] = output_dir / "flow_x_maps" / f"{stem}.png"
    if decoded.nuclei_type_map is not None:
        output_paths["nuclei_type_map"] = output_dir / "nuclei_type_maps" / f"{stem}.png"
    for path in output_paths.values():
        os.makedirs(path.parent, exist_ok=True)

    save_semantic_mask(segmentation.semantic_mask, output_paths["semantic_mask"])
    save_instance_mask(segmentation.instance_mask, output_paths["instance_mask"])
    Image.fromarray(overlay_semantic_mask(image, segmentation.semantic_mask)).save(output_paths["overlay"])
    Image.fromarray(overlay_instance_mask(image, segmentation.instance_mask)).save(output_paths["instance_overlay"])
    save_scalar_map(decoded.probability_map, output_paths["probability_map"])
    if decoded.distance_map is not None:
        save_scalar_map(decoded.distance_map, output_paths["distance_map"])
    if decoded.hover_map is not None:
        save_scalar_map(
            (decoded.hover_map[..., 0] + 1.0) / 2.0,
            output_paths["horizontal_map"],
        )
        save_scalar_map(
            (decoded.hover_map[..., 1] + 1.0) / 2.0,
            output_paths["vertical_map"],
        )
    if decoded.flow_map is not None:
        save_scalar_map(
            np.clip(decoded.flow_map[..., 0] / 10.0 + 0.5, 0.0, 1.0),
            output_paths["flow_y_map"],
        )
        save_scalar_map(
            np.clip(decoded.flow_map[..., 1] / 10.0 + 0.5, 0.0, 1.0),
            output_paths["flow_x_map"],
        )
    if decoded.nuclei_type_map is not None:
        type_ids = np.argmax(decoded.nuclei_type_map, axis=-1).astype(np.uint8)
        Image.fromarray(type_ids).save(output_paths["nuclei_type_map"])
    Image.fromarray(colorize_instance_mask(segmentation.instance_mask)).save(output_paths["instance_preview"])

    output_metadata = dict(metadata)
    output_metadata["outputs"] = {
        key: os.path.normpath(str(path)) for key, path in output_paths.items()
    }
    save_json(output_metadata, output_paths["metadata"])
    return output_paths
