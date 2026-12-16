"""Theme state and matplotlib rcParams for stylia.

The active theme is one :class:`~stylia.formats.Format` (size) plus one
:class:`~stylia.styles.Style` (colours). :func:`rc_params` turns any pair into
a plain rcParams dictionary without touching matplotlib; :func:`use`,
:func:`context` and :func:`reset` apply, scope or undo it.

Examples
--------
>>> import stylia
>>> stylia.set_format("slide")
>>> with stylia.context(style="ersilia"):
...     fig, axs = stylia.create_figure()
>>> stylia.reset()  # back to matplotlib's settings from before stylia
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import matplotlib as mpl
import numpy as np

from . import formats as _formats
from . import styles as _styles
from .colors.named import named_colors_class
from .formats import Format
from .styles import Style

FONT_FAMILY = ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"]

_current_format: Format = _formats.PRINT
_current_style: Style = _styles.ARTICLE
_original_rc: dict[str, Any] | None = None

# ---------------------------------------------------------------------------
# Pure rcParams builders
# ---------------------------------------------------------------------------


def base_rc() -> dict[str, Any]:
    """Return the rcParams shared by every format and style."""
    return {
        "font.family": "sans-serif",
        "font.sans-serif": list(FONT_FAMILY),
        # Embed TrueType fonts so text stays editable in Illustrator/Inkscape.
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.autolayout": True,
        "figure.facecolor": "white",
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "grid.alpha": 0.6,
        "patch.linewidth": 0,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.framealpha": 0.8,
        "legend.edgecolor": "none",
        "legend.loc": "upper right",
    }


def format_rc(fmt: str | Format) -> dict[str, Any]:
    """Return the size-related rcParams for a format.

    Parameters
    ----------
    fmt : str or Format
        Format name or object.

    Returns
    -------
    dict
        rcParams for font sizes, line widths and marker sizes.
    """
    f = _formats.get(fmt)
    return {
        "font.size": f.fontsize_small,
        "axes.titlesize": f.fontsize,
        "axes.labelsize": f.fontsize,
        "xtick.labelsize": f.fontsize,
        "ytick.labelsize": f.fontsize,
        "legend.fontsize": f.fontsize,
        "figure.titlesize": f.fontsize,
        "axes.linewidth": f.linewidth,
        "lines.linewidth": f.linewidth,
        "lines.markersize": float(np.sqrt(f.markersize)),
        "grid.linewidth": f.linewidth * 0.5,
        "xtick.major.width": f.linewidth,
        "ytick.major.width": f.linewidth,
    }


def style_rc(style: str | Style) -> dict[str, Any]:
    """Return the colour-related rcParams for a style.

    Parameters
    ----------
    style : str or Style
        Style name or object.

    Returns
    -------
    dict
        rcParams for foreground colours, grid colour and colour cycle.
    """
    s = _styles.get(style)
    return {
        "text.color": s.fg,
        "axes.labelcolor": s.fg,
        "axes.titlecolor": s.fg,
        "axes.edgecolor": s.fg,
        "xtick.color": s.fg,
        "ytick.color": s.fg,
        "grid.color": s.grid_color,
        "axes.prop_cycle": mpl.cycler("color", list(s.cycle)),
    }


def rc_params(
    format: str | Format | None = None, style: str | Style | None = None
) -> dict[str, Any]:
    """Return the full rcParams for a format and style, without applying them.

    Parameters
    ----------
    format : str or Format, optional
        Defaults to the active format.
    style : str or Style, optional
        Defaults to the active style.

    Returns
    -------
    dict
        rcParams suitable for ``matplotlib.rcParams.update`` or
        ``matplotlib.rc_context``.
    """
    params = base_rc()
    params.update(format_rc(format if format is not None else _current_format))
    params.update(style_rc(style if style is not None else _current_style))
    return params


# ---------------------------------------------------------------------------
# Applying, scoping and undoing
# ---------------------------------------------------------------------------


def _snapshot() -> dict[str, Any]:
    rc = dict(mpl.rcParams.copy())
    rc.pop("backend", None)  # never switch backends on restore
    return rc


def use(format: str | Format | None = None, style: str | Style | None = None) -> None:
    """Make a format and style active and apply them to matplotlib.

    Parameters
    ----------
    format : str or Format, optional
        Format to activate. Keeps the current one if omitted.
    style : str or Style, optional
        Style to activate. Keeps the current one if omitted.
    """
    global _current_format, _current_style, _original_rc
    new_fmt = _formats.get(format) if format is not None else _current_format
    new_style = _styles.get(style) if style is not None else _current_style
    if _original_rc is None:
        _original_rc = _snapshot()
    _current_format, _current_style = new_fmt, new_style
    mpl.rcParams.update(rc_params())


def set_format(fmt: str | Format) -> None:
    """Set the output format, for example ``"print"`` (default) or ``"slide"``.

    Raises
    ------
    ValueError
        If the format is not registered.
    """
    use(format=fmt)


def set_style(style: str | Style) -> None:
    """Set the visual style, for example ``"article"`` (default) or ``"ersilia"``.

    Raises
    ------
    ValueError
        If the style is not registered.
    """
    use(style=style)


@contextmanager
def context(format: str | Format | None = None, style: str | Style | None = None) -> Iterator[None]:
    """Apply a format and style only inside a ``with`` block.

    Both the stylia state and matplotlib's rcParams are restored on exit.

    Parameters
    ----------
    format : str or Format, optional
        Format for the block. Keeps the current one if omitted.
    style : str or Style, optional
        Style for the block. Keeps the current one if omitted.

    Examples
    --------
    >>> with stylia.context(format="slide", style="ersilia"):
    ...     fig, axs = stylia.create_figure()
    ...     stylia.save_figure("talk.png")
    """
    global _current_format, _current_style
    prev = (_current_format, _current_style)
    with mpl.rc_context():
        try:
            use(format, style)
            yield
        finally:
            _current_format, _current_style = prev


def reset() -> None:
    """Restore matplotlib's rcParams to what they were before stylia applied any.

    The active format and style are set back to ``"print"`` and
    ``"article"``. Call :func:`use` to apply stylia again.
    """
    global _current_format, _current_style
    if _original_rc is not None:
        dict.update(mpl.rcParams, _original_rc)
    _current_format, _current_style = _formats.PRINT, _styles.ARTICLE


# ---------------------------------------------------------------------------
# Accessors for the active theme
# ---------------------------------------------------------------------------


def get_format() -> str:
    """Return the name of the active format."""
    return _current_format.name


def get_style() -> str:
    """Return the name of the active style."""
    return _current_style.name


def get_format_spec() -> Format:
    """Return the active :class:`~stylia.formats.Format`."""
    return _current_format


def get_style_spec() -> Style:
    """Return the active :class:`~stylia.styles.Style`."""
    return _current_style


def get_size() -> float:
    """Return the reference width in inches for the active format."""
    return _current_format.width


def get_default_height_ratio() -> float:
    """Return the default figure height as a fraction of the reference width."""
    return _current_format.height_ratio


def get_linewidth() -> float:
    """Return the thin line width for the active format."""
    return _current_format.linewidth


def get_fontsize_big() -> float:
    """Return the large font size (panel letters) for the active format."""
    return _current_format.fontsize_big


def get_markersize(size: str = "normal") -> float:
    """Return the scatter marker area for the active format.

    Parameters
    ----------
    size : {"small", "normal", "big"}
        Size tier, for use as ``s=`` in ``ax.scatter``.

    Returns
    -------
    float
        Marker area in points squared.
    """
    return _current_format.get_markersize(size)


def get_fg_color() -> str:
    """Return the foreground colour for the active style."""
    return _current_style.fg


def get_color_cycle() -> list[str]:
    """Return the colour cycle (hex codes) for the active style."""
    return list(_current_style.cycle)


def get_named_colors_class() -> type:
    """Return the named-colour class matching the active style."""
    return named_colors_class(_current_style.named_palette)
