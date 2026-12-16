"""Backward-compatible import path. Use :mod:`stylia.colors` instead."""

from .categorical import CategoricalPalette  # noqa: F401
from .colormaps import (  # noqa: F401
    CONTINUOUS_CMAP_PERCENTILE_CUTS,
    CyclicColormap,
    DivergingColormap,
    FadingColormap,
    SpectralColormap,
)
from .named import ArticleColors, ErsiliaColors  # noqa: F401


def __getattr__(name: str):
    from .._deprecation import resolve

    return resolve(name, __name__)
