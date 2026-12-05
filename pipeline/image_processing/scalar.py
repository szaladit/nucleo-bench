"""Classical scalar-map and mask algorithms, followed by configurable chains.

The named C# coursework algorithms operate on decoded [0,1] intensity maps,
before thresholding. Binary cleanup and instance reconstruction follow scalar-map
processing; instance IDs and reference annotations are never treated as intensities.
"""

import math
import cv2
import numpy as np

from pipeline.image_processing.settings import postprocessing_settings, processing_settings, diagnostics_settings
from pipeline.image_processing.utils import (
    convolve, gaussian_kernel, radius_size, positive, equalization_table,
    gradient_maxima, write_diagnostics,
)


def _prepare_probability_map(probability_map):
    probability_map = np.asarray(probability_map)
    if probability_map.ndim != 2 or not probability_map.size or not np.isfinite(probability_map).all():
        raise ValueError("Thresholding requires a nonempty finite 2D probability map.")
    return probability_map


def _prepare_binary_mask(binary_mask):
    mask = (np.asarray(binary_mask) > 0).astype(np.uint8)
    if mask.ndim != 2 or not mask.size:
        raise ValueError("Morphology requires a nonempty 2D binary mask.")
    return mask


def _prepare_intensity_map(image):
    image = _prepare_probability_map(image)
    if np.any((image < 0) | (image > 1)):
        raise ValueError("Scalar image processing requires values in [0, 1], not instance label IDs.")
    dtype = np.uint8 if image.dtype.kind in "bui" else np.float32
    return image.astype(dtype, copy=True)


def clahe(image, clip_limit=2.0, grid_size=8):
    """Apply CLAHE to a 16-bit histogram of a scalar [0,1] map."""
    image = _prepare_intensity_map(image)
    clip_limit = positive(clip_limit, "CLAHE clip limit")
    if isinstance(grid_size, bool) or not isinstance(grid_size, int) or grid_size < 1:
        raise ValueError("CLAHE grid size must be a positive integer.")
    equalizer = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(grid_size, grid_size))
    return equalizer.apply(np.rint(image.astype(np.float64) * 65535).astype(np.uint16)).astype(np.float32) / 65535


def median_filter(image, kernel_size=3):
    """Median smoothing without quantizing probabilities to display bytes."""
    image = _prepare_intensity_map(image).astype(np.float32)
    processing_settings({"postprocessing_filter": "median", "postprocessing_median_kernel_size": kernel_size}, "postprocessing")
    if kernel_size in (3, 5):
        return cv2.medianBlur(image, kernel_size)
    from scipy.ndimage import median_filter as scalar_median
    return scalar_median(image, size=kernel_size, mode="nearest").astype(np.float32)


def negate(image):
    """Invert a scalar prediction map: 1 - value."""
    return (1.0 - _prepare_intensity_map(image)).astype(np.float32)


def gamma(image, gamma=1.0):
    """Apply x^gamma to a scalar prediction map."""
    exponent = positive(gamma, "Gamma")
    return np.power(_prepare_intensity_map(image).astype(np.float64), exponent).astype(np.float32)


def logarithmic(image, coefficient=None):
    """Normalized C# logarithmic transform, clipped to [0,1]."""
    coefficient = positive(255.0 / math.log(256.0) if coefficient is None else coefficient, "Logarithmic coefficient")
    return np.clip(coefficient * np.log1p(255.0 * _prepare_intensity_map(image).astype(np.float64)) / 255.0, 0, 1).astype(np.float32)


def grayscale(image):
    """A scalar map already has one intensity channel; return an independent copy."""
    return _prepare_intensity_map(image).astype(np.float32)


def histogram(image):
    """Return 256 intensity counts; this does not change predictions."""
    quantized = np.rint(_prepare_intensity_map(image).astype(np.float64) * 255).astype(np.uint8)
    return np.bincount(quantized.ravel(), minlength=256)


def histogram_equalization(image):
    """Global CDF remapping of a scalar map through the C# 256-bin definition."""
    quantized = np.rint(_prepare_intensity_map(image).astype(np.float64) * 255).astype(np.uint8)
    return equalization_table(quantized)[quantized].astype(np.float32) / 255


def averaging_filter(image, radius=1):
    """Average scalar predictions with edge replication, before thresholding."""
    size = radius_size(radius)
    return np.clip(convolve(_prepare_intensity_map(image), np.full((size, size), 1.0 / (size * size))), 0, 1).astype(np.float32)


def gaussian_filter(image, radius=1, sigma=1.0):
    """Gaussian smoothing of scalar predictions with edge replication."""
    return np.clip(convolve(_prepare_intensity_map(image), gaussian_kernel(radius, sigma)), 0, 1).astype(np.float32)


def sobel(image):
    """Return Sobel magnitude clipped to [0,1] as an experimental scalar map."""
    image = _prepare_intensity_map(image)
    horizontal = convolve(image, np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]))
    vertical = convolve(image, np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]]))
    return np.clip(np.sqrt(horizontal * horizontal + vertical * vertical), 0, 1).astype(np.float32)


def laplacian(image):
    """Return absolute four-neighbour Laplacian clipped to [0,1]."""
    response = convolve(_prepare_intensity_map(image), np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]]))
    return np.clip(np.abs(response), 0, 1).astype(np.float32)


def feature_points(image, threshold=40):
    """Return (x,y) gradient maxima; threshold uses the original 0-255 scale."""
    return gradient_maxima(_prepare_intensity_map(image).astype(np.float64) * 255.0, threshold)


def _elliptical_kernel(kernel_size):
    settings = postprocessing_settings({"morphology_opening_size": kernel_size})
    size = settings["morphology_opening_size"]
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)) if size > 1 else None


def fixed_threshold(probability_map, threshold):
    """Return the binary foreground and the supplied global threshold."""
    probability_map = _prepare_probability_map(probability_map)
    if not np.isfinite(threshold):
        raise ValueError("The fixed threshold must be finite.")
    return (probability_map > threshold).astype(np.uint8), float(threshold)


def otsu_threshold(probability_map):
    """Return a binary mask and Otsu's threshold from a 16-bit probability histogram."""
    probability_map = _prepare_probability_map(probability_map)
    if np.any((probability_map < 0) | (probability_map > 1)):
        raise ValueError("Otsu requires probabilities in the [0, 1] range.")
    quantized = np.rint(probability_map * 65535).astype(np.uint16)
    selected, mask = cv2.threshold(quantized, 0, 1, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    return mask.astype(np.uint8), float(selected) / 65535


def erosion(binary_mask, kernel_size=3):
    """Grayscale erosion of a scalar map or binary foreground; outside is zero."""
    mask = _prepare_intensity_map(binary_mask)
    kernel = _elliptical_kernel(kernel_size)
    if kernel is None:
        return mask
    return cv2.erode(mask, kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)


def dilation(binary_mask, kernel_size=3):
    """Grayscale dilation of a scalar map or binary foreground; outside is zero."""
    mask = _prepare_intensity_map(binary_mask)
    kernel = _elliptical_kernel(kernel_size)
    if kernel is None:
        return mask
    return cv2.dilate(mask, kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)


def opening(binary_mask, kernel_size=3):
    """Erosion followed by dilation, typically removing small foreground noise."""
    return dilation(erosion(binary_mask, kernel_size), kernel_size)


def closing(binary_mask, kernel_size=3):
    """Dilation followed by erosion, typically closing small gaps."""
    return erosion(dilation(binary_mask, kernel_size), kernel_size)


def fill_holes(binary_mask):
    """Fill enclosed holes, keeping four-connected exterior background unchanged."""
    mask = _prepare_binary_mask(binary_mask)
    flooded = np.pad(mask, 1, constant_values=0)
    cv2.floodFill(flooded, None, (0, 0), 1, flags=4)
    return (mask | (1 - flooded[1:-1, 1:-1])).astype(np.uint8)


def remove_small_objects(instance_mask, min_area):
    """Remove labels smaller than min_area pixels, then relabel surviving objects."""
    if min_area <= 0:
        return instance_mask
    instance_mask = np.asarray(instance_mask)
    output = instance_mask.copy()
    labels, counts = np.unique(instance_mask, return_counts=True)
    for label, count in zip(labels, counts):
        if label == 0:
            continue
        if count < min_area:
            output[instance_mask == label] = 0
    return relabel_instances(output)


def connected_components(binary_mask, min_area=0, connectivity=8):
    """Assign an integer label to every connected foreground component."""
    binary_mask = np.asarray(binary_mask).astype(np.uint8)
    if binary_mask.ndim != 2:
        raise ValueError("connected_components expects a 2D mask.")
    if connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8.")
    _, labels = cv2.connectedComponents(binary_mask, connectivity=connectivity)
    return remove_small_objects(labels.astype(np.uint16), min_area)


def distance_transform(binary_mask):
    """Return each foreground pixel's Euclidean distance to the background."""
    binary_mask = _prepare_binary_mask(binary_mask)
    return cv2.distanceTransform(binary_mask, cv2.DIST_L2, 5)


def watershed(binary_mask, probability_map=None, distance_threshold_ratio=0.4, min_area=0):
    """Split foreground using markers from its geometric distance transform."""
    binary_mask = np.asarray(binary_mask).astype(np.uint8)
    if binary_mask.ndim != 2:
        raise ValueError("watershed expects a 2D mask.")
    if not 0 < distance_threshold_ratio <= 1:
        raise ValueError("distance_threshold_ratio must be in the (0, 1] range.")
    if not np.any(binary_mask):
        return np.zeros(binary_mask.shape, dtype=np.uint16)

    distance_map = distance_transform(binary_mask)
    max_distance = distance_map.max()
    if max_distance <= 0:
        return np.zeros(binary_mask.shape, dtype=np.uint16)
    sure_foreground = (distance_map >= distance_threshold_ratio * max_distance).astype(np.uint8)
    _, markers = cv2.connectedComponents(sure_foreground)
    markers = markers.astype(np.int32) + 1
    unknown = (binary_mask > 0) & (sure_foreground == 0)
    markers[unknown] = 0
    markers = cv2.watershed(_to_watershed_image(probability_map, distance_map), markers)
    instance_mask = np.zeros(binary_mask.shape, dtype=np.uint16)
    foreground = markers > 1
    instance_mask[foreground] = (markers[foreground] - 1).astype(np.uint16)
    return remove_small_objects(relabel_instances(instance_mask), min_area)


def watershed_from_distance_map(binary_mask, distance_map, marker_threshold=0.35, min_area=0):
    """Watershed variant whose markers come from the model's learned distance map."""
    binary_mask = np.asarray(binary_mask).astype(np.uint8)
    distance_map = np.asarray(distance_map, dtype=np.float32)
    if binary_mask.ndim != 2:
        raise ValueError("watershed_from_distance_map expects a 2D mask.")
    if distance_map.shape != binary_mask.shape:
        raise ValueError("distance_map shape must match binary_mask shape.")
    if not np.any(binary_mask):
        return np.zeros(binary_mask.shape, dtype=np.uint16)

    marker_mask = ((distance_map > marker_threshold) & (binary_mask > 0)).astype(np.uint8)
    marker_count, markers = cv2.connectedComponents(marker_mask)
    if marker_count <= 1:
        return connected_components(binary_mask, min_area=min_area)
    markers = markers.astype(np.int32)
    unknown = ((binary_mask > 0) & (markers == 0)).astype(np.uint8)
    watershed_markers = markers + 1
    watershed_markers[binary_mask == 0] = 0
    watershed_markers[unknown > 0] = 0
    image = np.stack([
        (binary_mask * 255).astype(np.uint8),
        (np.clip(distance_map, 0.0, 1.0) * 255).astype(np.uint8),
        np.zeros_like(binary_mask, dtype=np.uint8),
    ], axis=2)
    labels = cv2.watershed(image, watershed_markers)
    instance_mask = np.where(labels > 1, labels - 1, 0)
    instance_mask[binary_mask == 0] = 0
    return remove_small_objects(instance_mask, min_area)


def relabel_instances(instance_mask):
    """Make positive instance labels contiguous, keeping zero as background."""
    instance_mask = np.asarray(instance_mask)
    output = np.zeros(instance_mask.shape, dtype=np.uint16)
    next_label = 1
    for label in np.unique(instance_mask):
        if label == 0:
            continue
        output[instance_mask == label] = next_label
        next_label += 1
    return output


def _to_watershed_image(probability_map, distance_map):
    source = distance_map if probability_map is None else probability_map
    source = np.asarray(source, dtype=np.float32)
    if source.max() > source.min():
        source = (source - source.min()) / (source.max() - source.min())
    else:
        source = np.zeros_like(source, dtype=np.float32)
    return cv2.cvtColor(np.clip(source * 255, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)


# Configurable chains: these only select and combine the algorithms above.
def apply_image_processing(image, config):
    """Process the decoded scalar prediction before thresholding/reconstruction."""
    settings = processing_settings(config, "postprocessing")
    method = settings["method"]
    if method == "none":
        return image
    if method == "clahe":
        return clahe(image, settings["clip_limit"], settings["grid_size"])
    if method == "median":
        return median_filter(image, settings["kernel_size"])
    if method == "gamma":
        return gamma(image, settings["gamma"])
    if method == "logarithmic":
        return logarithmic(image, settings["coefficient"])
    if method == "average":
        return averaging_filter(image, settings["radius"])
    if method == "gaussian":
        return gaussian_filter(image, settings["radius"], settings["sigma"])
    if method in {"erosion", "dilation", "opening", "closing"}:
        return {"erosion": erosion, "dilation": dilation, "opening": opening, "closing": closing}[method](image, settings["kernel_size"]).astype(np.float32)
    return {"negate": negate, "grayscale": grayscale, "equalize": histogram_equalization,
            "sobel": sobel, "laplacian": laplacian}[method](image)


def save_processing_diagnostics(image, config, destination):
    """Analyze an already processed scalar map, without reading annotations."""
    settings = diagnostics_settings(config, "postprocessing")
    counts = histogram(image) if settings["save_histogram"] else None
    points = feature_points(image, settings["feature_threshold"]) if settings["save_feature_points"] else None
    return write_diagnostics(image, counts, points, destination)


def threshold_probability_map(probability_map, threshold, method="fixed"):
    if method == "fixed":
        return fixed_threshold(probability_map, threshold)
    if method == "otsu":
        return otsu_threshold(probability_map)
    raise ValueError("Thresholding method must be 'fixed' or 'otsu'.")


def probability_to_binary_mask(probability_map, threshold, method="fixed"):
    return threshold_probability_map(probability_map, threshold, method)[0]


def clean_binary_mask(binary_mask, config):
    """Apply opening, closing, then optional hole filling. 0 disables a kernel."""
    settings = postprocessing_settings(config)
    mask = _prepare_binary_mask(binary_mask)
    if settings["morphology_opening_size"] > 1:
        mask = opening(mask, settings["morphology_opening_size"])
    if settings["morphology_closing_size"] > 1:
        mask = closing(mask, settings["morphology_closing_size"])
    if settings["fill_holes"]:
        mask = fill_holes(mask)
    return mask


def binary_mask_to_instances(
    binary_mask, method="connected_components", distance_map=None, probability_map=None,
    marker_threshold=0.35, min_area=0, watershed_distance_threshold_ratio=0.4,
):
    method = method.lower()
    if method == "connected_components":
        return connected_components(binary_mask, min_area=min_area)
    if method == "watershed":
        if distance_map is not None:
            return watershed_from_distance_map(
                binary_mask, distance_map, marker_threshold=marker_threshold, min_area=min_area,
            )
        return watershed(
            binary_mask, probability_map=probability_map,
            distance_threshold_ratio=watershed_distance_threshold_ratio, min_area=min_area,
        )
    raise ValueError(f"Unknown instance extraction method: {method}. Available: connected_components, watershed")


def probability_to_instances(
    probability_map, threshold, method="connected_components", distance_map=None,
    marker_threshold=0.35, min_area=0, watershed_distance_threshold_ratio=0.4,
):
    binary_mask = probability_to_binary_mask(probability_map, threshold)
    return binary_mask_to_instances(
        binary_mask, method=method, distance_map=distance_map, probability_map=probability_map,
        marker_threshold=marker_threshold, min_area=min_area,
        watershed_distance_threshold_ratio=watershed_distance_threshold_ratio,
    )
