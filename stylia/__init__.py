"""Stylia: publication-ready matplotlib figures for Ersilia.

Importing stylia registers its fonts and colormaps and applies the default
theme (``"print"`` format, ``"article"`` style) to matplotlib. Use
:func:`set_format`, :func:`set_style`, :func:`context` and :func:`reset` to
change, scope or undo it.
"""

from __future__ import annotations

from typing import Any

from . import formats, palettes, styles
from ._deprecation import resolve as _resolve_deprecated
from ._version import __version__
from .colors import (
    ArticleColors,
    CategoricalPalette,
    CyclicColormap,
    DivergingColormap,
    ErsiliaColors,
    FadingColormap,
    SpectralColormap,
    register_cmaps,
    register_named_palette,
)
from .figure import AxisManager, create_figure, label, save_figure, stylize
from .fonts import register_fonts
from .formats import Format, register_format
from .styles import Style, register_style
from .theme import (
    context,
    get_format,
    get_format_spec,
    get_markersize,
    get_size,
    get_style,
    get_style_spec,
    rc_params,
    reset,
    set_format,
    set_style,
    use,
)
from .vars import (
    SLIDE_FONTSIZE,
    SLIDE_FONTSIZE_BIG,
    SLIDE_FONTSIZE_SMALL,
    SLIDE_LINEWIDTH,
    SLIDE_LINEWIDTH_THICK,
    SLIDE_MARKERSIZE,
    SLIDE_MARKERSIZE_BIG,
    SLIDE_MARKERSIZE_SMALL,
    SLIDE_SIZE,
)

__all__ = [
    "ArticleColors",
    "AxisManager",
    "CategoricalPalette",
    "CyclicColormap",
    "DivergingColormap",
    "ErsiliaColors",
    "FadingColormap",
    "Format",
    "SpectralColormap",
    "Style",
    "__version__",
    "context",
    "create_figure",
    "formats",
    "get_format",
    "get_format_spec",
    "get_markersize",
    "get_size",
    "get_style",
    "get_style_spec",
    "label",
    "palettes",
    "rc_params",
    "register_cmaps",
    "register_fonts",
    "register_format",
    "register_named_palette",
    "register_style",
    "reset",
    "save_figure",
    "set_format",
    "set_style",
    "styles",
    "stylize",
    "use",
    "SLIDE_FONTSIZE",
    "SLIDE_FONTSIZE_BIG",
    "SLIDE_FONTSIZE_SMALL",
    "SLIDE_LINEWIDTH",
    "SLIDE_LINEWIDTH_THICK",
    "SLIDE_MARKERSIZE",
    "SLIDE_MARKERSIZE_BIG",
    "SLIDE_MARKERSIZE_SMALL",
    "SLIDE_SIZE",
]

# Constants that follow the active format: attribute name -> Format field.
_DYNAMIC = {
    "SIZE": "width",
    "FONTSIZE_SMALL": "fontsize_small",
    "FONTSIZE": "fontsize",
    "FONTSIZE_BIG": "fontsize_big",
    "MARKERSIZE_SMALL": "markersize_small",
    "MARKERSIZE": "markersize",
    "MARKERSIZE_BIG": "markersize_big",
    "LINEWIDTH": "linewidth",
    "LINEWIDTH_THICK": "linewidth_thick",
}


def __getattr__(name: str) -> Any:
    if name in _DYNAMIC:
        return getattr(get_format_spec(), _DYNAMIC[name])
    if name == "NamedColors":
        from .theme import get_named_colors_class

        return get_named_colors_class()
    return _resolve_deprecated(name, __name__)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(_DYNAMIC) | {"NamedColors"})


register_fonts()
register_cmaps()
use()
