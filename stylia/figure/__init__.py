"""Figure creation and saving."""

from __future__ import annotations

from collections.abc import Sequence
from os import PathLike
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.layout_engine import TightLayoutEngine

from .. import theme
from .figure import AxisManager, label, stylize

__all__ = ["AxisManager", "create_figure", "label", "save_figure", "stylize"]


def create_figure(
    nrows: int = 1,
    ncols: int = 1,
    height: float | None = None,
    width: float | None = None,
    width_ratios: Sequence[float] | None = None,
    height_ratios: Sequence[float] | None = None,
    **kwargs: Any,
) -> tuple[Figure, AxisManager]:
    """Create a figure sized and styled for the active format and style.

    Parameters
    ----------
    nrows, ncols : int, optional
        Number of subplot rows and columns.
    height : float, optional
        Figure height as a fraction of ``stylia.SIZE``. Defaults to the
        format's height ratio (0.5 for print, 0.3 for slide).
    width : float, optional
        Figure width as a fraction of ``stylia.SIZE``. Default 1.0.
    width_ratios, height_ratios : sequence of float, optional
        Relative sizes of subplot columns and rows.
    **kwargs
        Passed to :func:`matplotlib.pyplot.subplots` (for example
        ``sharex=True``, ``subplot_kw={"projection": "polar"}``).

    Returns
    -------
    fig : matplotlib.figure.Figure
        The figure.
    axs : AxisManager
        The axes, styled.
    """
    size = theme.get_size()
    width = 1.0 if width is None else width
    height = theme.get_default_height_ratio() if height is None else height
    gridspec_kw = dict(kwargs.pop("gridspec_kw", None) or {})
    if width_ratios is not None:
        gridspec_kw["width_ratios"] = width_ratios
    if height_ratios is not None:
        gridspec_kw["height_ratios"] = height_ratios
    fig, axs = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=(width * size, height * size),
        gridspec_kw=gridspec_kw,
        squeeze=False,
        **kwargs,
    )
    fig.patch.set_facecolor("white")
    return fig, AxisManager(axs)


def save_figure(
    filename: str | PathLike,
    pad: float | None = None,
    fig: Figure | None = None,
    dpi: float = 600,
    **kwargs: Any,
) -> None:
    """Save a figure with tight layout at publication resolution.

    Parameters
    ----------
    filename : str or path-like
        Output path; the extension sets the format (``.png``, ``.pdf``, ...).
    pad : float, optional
        Padding for ``tight_layout``, as a fraction of the font size.
    fig : matplotlib.figure.Figure, optional
        Figure to save. Defaults to the current figure.
    dpi : float, optional
        Resolution for raster formats. Default 600.
    **kwargs
        Passed to :meth:`matplotlib.figure.Figure.savefig`. Defaults:
        ``transparent=False``, ``bbox_inches="tight"``.
    """
    fig = fig if fig is not None else plt.gcf()
    engine = fig.get_layout_engine()
    if engine is None or isinstance(engine, TightLayoutEngine):
        fig.tight_layout(**({} if pad is None else {"pad": pad}))
    kwargs.setdefault("transparent", False)
    kwargs.setdefault("bbox_inches", "tight")
    fig.savefig(filename, dpi=dpi, **kwargs)
