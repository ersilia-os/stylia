"""Small colour helpers shared across stylia."""

from __future__ import annotations

import colorsys
from collections.abc import Sequence

import matplotlib.colors as mc

Color = tuple[float, ...]


def lighten_color(rgb_color: Sequence[float] | str, factor: float = 1) -> Color:
    """Lighten (or darken) a colour by scaling its distance to white.

    Parameters
    ----------
    rgb_color : sequence of float or str
        RGB or RGBA tuple in ``[0, 1]``, or any matplotlib colour spec.
    factor : float, optional
        ``1`` keeps the colour, ``0`` gives white, values above 1 darken.

    Returns
    -------
    tuple of float
        RGB (or RGBA, if the input had an alpha channel) tuple.
    """
    c = mc.to_rgba(rgb_color)
    has_alpha = not isinstance(rgb_color, str) and len(rgb_color) == 4
    h, lum, s = colorsys.rgb_to_hls(*c[:3])
    rgb = colorsys.hls_to_rgb(h, 1 - factor * (1 - lum), s)
    return (*rgb, c[3]) if has_alpha else tuple(rgb)


def set_transparency(rgb_color: Sequence[float] | str, alpha: float) -> Color:
    """Return the colour as an RGBA tuple with the given alpha.

    Parameters
    ----------
    rgb_color : sequence of float or str
        RGB or RGBA tuple, or any matplotlib colour spec.
    alpha : float
        Opacity in ``[0, 1]``.

    Returns
    -------
    tuple of float
        RGBA tuple.
    """
    return (*mc.to_rgb(rgb_color), alpha)


def hex_to_rgb(hex_color: str) -> Color:
    """Convert a ``#RRGGBB`` string to an RGB tuple in ``[0, 1]``."""
    return tuple(mc.to_rgb(hex_color))
