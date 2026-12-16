"""Axis styling, labelling and the :class:`AxisManager` grid wrapper."""

from __future__ import annotations

from collections.abc import Iterator
from functools import partial
from typing import Any

import numpy as np
from matplotlib.axes import Axes

from .. import theme


def _bar_with_ecolor(ax: Axes, *args: Any, ecolor: Any = None, **kwargs: Any) -> Any:
    # Matplotlib hard-codes black error bars in bar()/barh() (no rcParam), so
    # default them to the style's foreground colour instead.
    if ecolor is None:
        ecolor = getattr(ax, "_stylia_ecolor", "k")
    return Axes.bar(ax, *args, ecolor=ecolor, **kwargs)


def stylize(ax: Axes) -> Axes:
    """Apply the active stylia theme to an existing axis.

    Axes made with :func:`stylia.create_figure` are styled already; use this
    for axes created another way (for example ``fig.add_subplot``). Labels
    and data are left untouched. Error bars drawn by ``ax.bar`` and
    ``ax.barh`` default to the style's foreground colour (plum in the
    ``ersilia`` style) instead of Matplotlib's fixed black.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axis to style.

    Returns
    -------
    matplotlib.axes.Axes
        The same axis.
    """
    fmt, style = theme.get_format_spec(), theme.get_style_spec()
    lw = fmt.linewidth
    ax.set_prop_cycle("color", list(style.cycle))
    ax.set_axisbelow(True)
    ax.grid(visible=True, linewidth=lw * 0.5, color=style.grid_color, alpha=0.6)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(lw)
        spine.set_color(style.fg)
    ax.tick_params(axis="both", width=lw, colors=style.fg)
    ax._stylia_ecolor = style.fg
    if type(ax).bar is Axes.bar:  # leave subclasses with their own bar() alone
        ax.bar = partial(_bar_with_ecolor, ax)
    return ax


def label(
    ax: Axes,
    xlabel: str | None = None,
    ylabel: str | None = None,
    title: str | None = None,
    abc: str | None = None,
) -> Axes:
    """Set axis labels, a title and a bold panel letter in one call.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axis to label.
    xlabel, ylabel, title : str, optional
        Text for the x label, y label and centred title.
    abc : str, optional
        Panel letter, drawn bold and left-aligned above the axis.

    Returns
    -------
    matplotlib.axes.Axes
        The same axis.
    """
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    if title is not None:
        ax.set_title(title)
    if abc is not None:
        ax.set_title(abc, loc="left", fontweight="bold", fontsize=theme.get_fontsize_big())
    return ax


class AxisManager:
    """Grid of axes with index, ``(row, col)`` and sequential access.

    Parameters
    ----------
    axs : Axes or array-like of Axes
        One axis, a 1-D sequence (treated as one row) or a 2-D grid.
    style : bool, optional
        Apply :func:`stylize` to every axis on construction. Default ``True``.

    Examples
    --------
    >>> fig, axs = stylia.create_figure(2, 2)
    >>> ax = axs.next()   # (0, 0)
    >>> ax = axs[0, 1]    # by position
    >>> ax = axs[3]       # by flat index
    >>> for ax in axs: ...
    """

    def __init__(self, axs: Any, style: bool = True) -> None:
        grid = np.empty((1, 1), dtype=object)
        if isinstance(axs, Axes):
            grid[0, 0] = axs
        else:
            arr = np.asarray(axs, dtype=object)
            grid = arr.reshape(1, -1) if arr.ndim <= 1 else arr.reshape(arr.shape[0], -1)
        self.axs: np.ndarray = grid
        self.axs_flat: np.ndarray = grid.ravel()
        self.current_i = 0
        if style:
            for ax in self.axs_flat:
                stylize(ax)

    @property
    def shape(self) -> tuple[int, int]:
        """Return ``(nrows, ncols)``."""
        return self.axs.shape

    def __getitem__(self, key: int | tuple[int, int] | slice) -> Axes | list[Axes]:
        if isinstance(key, slice):
            return list(self.axs_flat[key])
        if isinstance(key, tuple):
            i, j = key
            ax = self.axs[i, j]
            ncols = self.axs.shape[1]
            self.current_i = (i % self.axs.shape[0]) * ncols + (j % ncols) + 1
            return ax
        ax = self.axs_flat[key]
        self.current_i = (key % len(self.axs_flat)) + 1
        return ax

    def __len__(self) -> int:
        return len(self.axs_flat)

    def __iter__(self) -> Iterator[Axes]:
        return iter(self.axs_flat)

    def restart(self) -> None:
        """Make :meth:`next` start again from the first axis."""
        self.current_i = 0

    def next(self) -> Axes:
        """Return the next axis in row-major order.

        Raises
        ------
        IndexError
            If every axis has been returned already.
        """
        if self.current_i >= len(self.axs_flat):
            raise IndexError("No more axes; call restart() to start again.")
        ax = self.axs_flat[self.current_i]
        self.current_i += 1
        return ax
