"""Shared classical image-processing algorithms and their configuration.

Use ``rgb`` for HWC uint8 images and ``scalar`` for 2D prediction maps, binary
masks and instance labels. Both expose algorithms by name, e.g.
``rgb.gaussian_filter(image)`` or ``scalar.gaussian_filter(probability_map)``.
Stage services select and call these implementations; they do not duplicate them.

Modules are loaded on demand so importing the pure-Python ``settings`` module
does not load numerical libraries while the GUI starts.
"""

from importlib import import_module

__all__ = ["rgb", "scalar", "settings", "utils"]


def __getattr__(name):
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(f"{__name__}.{name}")
    globals()[name] = module
    return module
