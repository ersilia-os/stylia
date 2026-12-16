"""Colour tools: named colours, categorical palettes and colormaps."""

from .categorical import CategoricalPalette
from .colormaps import (
    CyclicColormap,
    DivergingColormap,
    FadingColormap,
    SpectralColormap,
    register_cmaps,
)
from .named import (
    ArticleColors,
    ErsiliaColors,
    NamedColors,
    named_colors_class,
    register_named_palette,
)

__all__ = [
    "ArticleColors",
    "CategoricalPalette",
    "CyclicColormap",
    "DivergingColormap",
    "ErsiliaColors",
    "FadingColormap",
    "NamedColors",
    "SpectralColormap",
    "named_colors_class",
    "register_cmaps",
    "register_named_palette",
]


def __getattr__(name: str):
    from .._deprecation import resolve

    return resolve(name, __name__)
