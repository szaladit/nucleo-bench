"""Numerical helpers for the RGB and scalar-map algorithm implementations.

The definitions follow ImageProcessing/ImageProcessor.cs from the neighbouring
C# coursework project: replicated borders, 30/59/11 grayscale weights, a 256-bin
histogram, and four-neighbour gradient maxima. No annotations are accepted here.
"""

import math
from pathlib import Path

import numpy as np


def positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")
    return float(value)


def radius_size(radius):
    if isinstance(radius, bool) or not isinstance(radius, int) or not 1 <= radius <= 10:
        raise ValueError("Filter radius must be an integer from 1 to 10.")
    return radius * 2 + 1


def convolve(image, kernel):
    """Float64 convolution with edge replication and C# row-major accumulation."""
    image = np.asarray(image, dtype=np.float64)
    radius = len(kernel) // 2
    pads = ((radius, radius), (radius, radius)) + (((0, 0),) if image.ndim == 3 else ())
    padded = np.pad(image, pads, mode="edge")
    result = np.zeros_like(image)
    height, width = image.shape[:2]
    for y in range(len(kernel)):
        for x in range(len(kernel)):
            result += padded[y:y + height, x:x + width] * kernel[y, x]
    return result


def gaussian_kernel(radius, sigma):
    size = radius_size(radius)
    sigma = positive(sigma, "Gaussian sigma")
    kernel = np.empty((size, size), dtype=np.float64)
    total = 0.0
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            variance = 2.0 * sigma * sigma
            value = (1.0 if x == y == 0 else 0.0) if variance == 0 else math.exp(-(x * x + y * y) / variance)
            kernel[y + radius, x + radius] = value
            total += value
    return kernel / total


def equalization_table(values):
    counts = np.bincount(np.asarray(values, dtype=np.uint8).ravel(), minlength=256)
    first = counts[counts > 0][0]
    denominator = max(1, int(counts.sum() - first))
    return np.clip(np.rint((np.cumsum(counts) - first) * 255.0 / denominator), 0, 255).astype(np.uint8)


def gradient_maxima(gray, threshold=40):
    """Return (x,y) coordinates; ties are retained as in the original C# code."""
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not math.isfinite(threshold) or threshold < 0:
        raise ValueError("Feature threshold must be finite and nonnegative.")
    gray = np.asarray(gray, dtype=np.float64)
    if min(gray.shape) < 3:
        return np.empty((0, 2), dtype=np.int32)
    response = np.zeros_like(gray)
    gx = gray[1:-1, 2:] - gray[1:-1, :-2]
    gy = gray[2:, 1:-1] - gray[:-2, 1:-1]
    response[1:-1, 1:-1] = gx * gx + gy * gy
    center = response[1:-1, 1:-1]
    selected = ((center >= threshold * threshold) & (center >= response[:-2, 1:-1])
                & (center >= response[2:, 1:-1]) & (center >= response[1:-1, :-2])
                & (center >= response[1:-1, 2:]))
    y, x = np.nonzero(selected)
    return np.column_stack((x + 1, y + 1)).astype(np.int32)


def write_diagnostics(image, counts, points, destination):
    """Save numerical analysis plus display images, separate from model data."""
    if counts is None and points is None:
        return {}
    from PIL import Image, ImageDraw

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    arrays = {}
    outputs = {}
    if counts is not None:
        arrays["histogram_counts"] = counts
        chart = Image.new("RGB", (640, 320), "white")
        draw = ImageDraw.Draw(chart)
        draw.text((40, 8), "Intensity histogram (256 bins); vertical axis: pixel count", fill="black")
        maximum = max(1, int(counts.max()))
        for index, count in enumerate(counts):
            x = 40 + index * 2
            draw.rectangle((x, 280 - int(240 * int(count) / maximum), x + 1, 280), fill="steelblue")
        draw.text((40, 290), "0", fill="black")
        draw.text((535, 290), "255", fill="black")
        draw.text((560, 40), str(maximum), fill="black")
        path = Path(str(destination) + ".histogram.png")
        chart.save(path)
        outputs["histogram"] = str(path)
    if points is not None:
        arrays["feature_points_xy"] = points
        display = np.asarray(image)
        if display.ndim == 2:
            display = np.repeat(np.clip(display * 255, 0, 255).astype(np.uint8)[:, :, None], 3, axis=2)
        marked = Image.fromarray(display.copy())
        draw = ImageDraw.Draw(marked)
        for x, y in points:
            draw.ellipse((int(x) - 3, int(y) - 3, int(x) + 3, int(y) + 3), outline="red", width=2)
        path = Path(str(destination) + ".features.png")
        marked.save(path)
        outputs["feature_points"] = str(path)
    path = Path(str(destination) + ".npz")
    np.savez_compressed(path, **arrays)
    outputs["arrays"] = str(path)
    return outputs
