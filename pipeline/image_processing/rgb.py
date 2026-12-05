"""Classical RGB algorithms, followed by their configurable dispatcher."""

import math
import numpy as np

from pipeline.image_processing.settings import preprocessing_settings, diagnostics_settings, step_config
from pipeline.image_processing.utils import (
    convolve, gaussian_kernel, radius_size, positive, equalization_table,
    gradient_maxima, write_diagnostics,
)


def _prepare_rgb_image(image):
    image = np.asarray(image)
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8 or not image.size:
        raise ValueError("Image processing requires an HWC uint8 RGB image.")
    return image


def clahe(image, clip_limit=2.0, grid_size=8):
    """Apply CLAHE to Lab luminance and return uint8 RGB without changing geometry."""
    import cv2

    settings = preprocessing_settings({
        "preprocessing_filter": "clahe", "clahe_clip_limit": clip_limit,
        "clahe_grid_size": grid_size,
    })
    image = _prepare_rgb_image(image)
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    size = settings["grid_size"]
    equalizer = cv2.createCLAHE(clipLimit=settings["clip_limit"], tileGridSize=(size, size))
    lab[:, :, 0] = equalizer.apply(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def median_filter(image, kernel_size=3):
    """Apply an odd-sized median filter independently to each RGB channel."""
    import cv2

    settings = preprocessing_settings({
        "preprocessing_filter": "median", "median_kernel_size": kernel_size,
    })
    return cv2.medianBlur(_prepare_rgb_image(image), settings["kernel_size"])


def negate(image):
    """Invert each RGB channel: 255 - value."""
    return 255 - _prepare_rgb_image(image)


def gamma(image, gamma=1.0):
    """Apply 255 * (value/255)^gamma with C#-style rounded byte output."""
    exponent = positive(gamma, "Gamma")
    table = np.clip(np.rint(255 * (np.arange(256, dtype=np.float64) / 255) ** exponent), 0, 255).astype(np.uint8)
    return table[_prepare_rgb_image(image)]


def logarithmic(image, coefficient=None):
    """Apply coefficient * log(1 + value) independently to RGB channels."""
    coefficient = positive(255.0 / math.log(256.0) if coefficient is None else coefficient, "Logarithmic coefficient")
    table = np.clip(np.rint(coefficient * np.log1p(np.arange(256, dtype=np.float64))), 0, 255).astype(np.uint8)
    return table[_prepare_rgb_image(image)]


def _gray_values(image):
    image = _prepare_rgb_image(image).astype(np.uint32)
    return ((image[:, :, 0] * 30 + image[:, :, 1] * 59 + image[:, :, 2] * 11) // 100).astype(np.uint8)


def grayscale(image):
    """Return 30/59/11 weighted grayscale repeated in three RGB channels."""
    return np.repeat(_gray_values(image)[:, :, None], 3, axis=2)


def histogram(image):
    """Return 256 grayscale intensity counts; this is analysis data, not an RGB input."""
    return np.bincount(_gray_values(image).ravel(), minlength=256)


def histogram_equalization(image):
    """Global CDF equalization of grayscale, returned in three channels, as in C#."""
    gray = _gray_values(image)
    equalized = equalization_table(gray)[gray]
    return np.repeat(equalized[:, :, None], 3, axis=2)


def averaging_filter(image, radius=1):
    """Average a (2*radius+1) square neighbourhood with replicated borders."""
    size = radius_size(radius)
    kernel = np.full((size, size), 1.0 / (size * size))
    return np.clip(np.rint(convolve(_prepare_rgb_image(image), kernel)), 0, 255).astype(np.uint8)


def gaussian_filter(image, radius=1, sigma=1.0):
    """Smooth RGB channels with a normalized Gaussian kernel and replicated borders."""
    return np.clip(np.rint(convolve(_prepare_rgb_image(image), gaussian_kernel(radius, sigma))), 0, 255).astype(np.uint8)


def sobel(image):
    """Return clipped Sobel gradient magnitude as three-channel grayscale."""
    gray = _gray_values(image)
    horizontal = convolve(gray, np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]))
    vertical = convolve(gray, np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]]))
    edges = np.clip(np.sqrt(horizontal * horizontal + vertical * vertical), 0, 255).astype(np.uint8)
    return np.repeat(edges[:, :, None], 3, axis=2)


def laplacian(image):
    """Return absolute four-neighbour Laplacian response as RGB grayscale."""
    response = convolve(_gray_values(image), np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]]))
    edges = np.clip(np.abs(response), 0, 255).astype(np.uint8)
    return np.repeat(edges[:, :, None], 3, axis=2)


def feature_points(image, threshold=40):
    """Return (x,y) coordinates of four-neighbour gradient maxima, without drawing."""
    return gradient_maxima(_gray_values(image), threshold)


def _morphology(image, kernel_size, operation):
    import cv2

    settings = preprocessing_settings({"preprocessing_filter": "opening", "morphology_kernel_size": kernel_size})
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (settings["kernel_size"], settings["kernel_size"]))
    return cv2.morphologyEx(_prepare_rgb_image(image), operation, kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)


def erosion(image, kernel_size=3):
    """Channel-wise grayscale erosion of RGB intensities."""
    import cv2
    return _morphology(image, kernel_size, cv2.MORPH_ERODE)


def dilation(image, kernel_size=3):
    """Channel-wise grayscale dilation of RGB intensities."""
    import cv2
    return _morphology(image, kernel_size, cv2.MORPH_DILATE)


def opening(image, kernel_size=3):
    """Grayscale erosion followed by dilation of the RGB channels."""
    import cv2
    return _morphology(image, kernel_size, cv2.MORPH_OPEN)


def closing(image, kernel_size=3):
    """Grayscale dilation followed by erosion of the RGB channels."""
    import cv2
    return _morphology(image, kernel_size, cv2.MORPH_CLOSE)


def apply_image_processing(image, config):
    """Select an algorithm before tiling, spatial augmentation and normalization."""
    settings = preprocessing_settings(config)
    if settings["method"] == "chain":
        result = image
        for step in settings["steps"]:
            processed = apply_image_processing(result, step_config(step))
            amount = step["amount"] / 100.0
            result = processed if amount == 1 else np.clip(
                np.rint(result.astype(np.float64) * (1 - amount) + processed.astype(np.float64) * amount), 0, 255,
            ).astype(np.uint8)
        return result
    if settings["method"] == "clahe":
        return clahe(image, settings["clip_limit"], settings["grid_size"])
    if settings["method"] == "median":
        return median_filter(image, settings["kernel_size"])
    method = settings["method"]
    if method == "negate":
        return negate(image)
    if method == "gamma":
        return gamma(image, settings["gamma"])
    if method == "logarithmic":
        return logarithmic(image, settings["coefficient"])
    if method == "grayscale":
        return grayscale(image)
    if method == "equalize":
        return histogram_equalization(image)
    if method == "average":
        return averaging_filter(image, settings["radius"])
    if method == "gaussian":
        return gaussian_filter(image, settings["radius"], settings["sigma"])
    if method == "sobel":
        return sobel(image)
    if method == "laplacian":
        return laplacian(image)
    if method in {"erosion", "dilation", "opening", "closing"}:
        algorithms = {"erosion": erosion, "dilation": dilation, "opening": opening, "closing": closing}
        return algorithms[method](image, settings["kernel_size"])
    return image


def save_processing_diagnostics(image, config, destination):
    """Analyze an already processed RGB image without changing it or any targets."""
    settings = diagnostics_settings(config, "preprocessing")
    counts = histogram(image) if settings["save_histogram"] else None
    points = feature_points(image, settings["feature_threshold"]) if settings["save_feature_points"] else None
    return write_diagnostics(image, counts, points, destination)
