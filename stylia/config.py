"""Backward-compatible import path. Use :mod:`stylia.theme` instead."""

from .theme import (  # noqa: F401
    get_color_cycle,
    get_default_height_ratio,
    get_fg_color,
    get_fontsize_big,
    get_format,
    get_linewidth,
    get_markersize,
    get_named_colors_class,
    get_size,
    get_style,
    reset,
    set_format,
    set_style,
    use,
)
from .theme import use as _apply_settings  # noqa: F401
