"""Output formats: figure width, font sizes, marker sizes and line widths.

A :class:`Format` describes the physical medium a figure is made for. Two
formats ship with stylia (``"print"`` and ``"slide"``); register your own
with :func:`register_format`::

    import stylia
    stylia.register_format(stylia.Format(
        name="single_column", width=3.5, height_ratio=0.8,
        fontsize_small=5, fontsize=6, fontsize_big=8,
        markersize_small=4, markersize=8, markersize_big=20,
        linewidth=0.5, linewidth_thick=1,
    ))
    stylia.set_format("single_column")
"""

from __future__ import annotations

from dataclasses import dataclass, replace

MARKERSIZE_TIERS = ("small", "normal", "big")


@dataclass(frozen=True)
class Format:
    """Physical dimensions for one output medium.

    Parameters
    ----------
    name : str
        Identifier used by :func:`stylia.set_format`.
    width : float
        Reference figure width in inches (``stylia.SIZE``). Figure widths and
        heights in :func:`stylia.create_figure` are fractions of this value.
    height_ratio : float
        Default figure height as a fraction of ``width``.
    fontsize_small, fontsize, fontsize_big : float
        Font sizes in points: base text, axis labels and ticks, panel letters.
    markersize_small, markersize, markersize_big : float
        Scatter marker areas in points squared (the ``s=`` argument).
    linewidth, linewidth_thick : float
        Line widths in points.
    """

    name: str
    width: float
    height_ratio: float
    fontsize_small: float
    fontsize: float
    fontsize_big: float
    markersize_small: float
    markersize: float
    markersize_big: float
    linewidth: float
    linewidth_thick: float

    def get_markersize(self, size: str = "normal") -> float:
        """Return the marker area for a size tier.

        Parameters
        ----------
        size : {"small", "normal", "big"}
            Size tier.

        Returns
        -------
        float
            Marker area in points squared.

        Raises
        ------
        ValueError
            If ``size`` is not a known tier.
        """
        if size not in MARKERSIZE_TIERS:
            raise ValueError(f"size must be one of {MARKERSIZE_TIERS}, got {size!r}")
        return {
            "small": self.markersize_small,
            "normal": self.markersize,
            "big": self.markersize_big,
        }[size]

    def derive(self, name: str, **changes: float) -> Format:
        """Return a copy of this format with a new name and some fields changed.

        Parameters
        ----------
        name : str
            Name of the new format.
        **changes
            Field values to override.

        Returns
        -------
        Format
            The new format (not registered).
        """
        return replace(self, name=name, **changes)


PRINT = Format(
    name="print",
    width=7.09,  # Nature two-column width
    height_ratio=0.5,
    fontsize_small=5,
    fontsize=6,
    fontsize_big=8,
    markersize_small=5,
    markersize=10,
    markersize_big=30,
    linewidth=0.5,
    linewidth_thick=1,
)

SLIDE = Format(
    name="slide",
    width=13.0,  # wide (16:9) slide width
    height_ratio=0.3,
    fontsize_small=8,
    fontsize=10,
    fontsize_big=13,
    markersize_small=8,
    markersize=15,
    markersize_big=45,
    linewidth=0.75,
    linewidth_thick=1.5,
)

_REGISTRY: dict[str, Format] = {PRINT.name: PRINT, SLIDE.name: SLIDE}


def register_format(fmt: Format, overwrite: bool = False) -> None:
    """Register a format so it can be selected with :func:`stylia.set_format`.

    Parameters
    ----------
    fmt : Format
        The format to register.
    overwrite : bool, optional
        Replace an existing format with the same name. Default ``False``.

    Raises
    ------
    ValueError
        If a format with that name exists and ``overwrite`` is ``False``.
    """
    if fmt.name in _REGISTRY and not overwrite:
        raise ValueError(f"Format {fmt.name!r} already exists; pass overwrite=True")
    _REGISTRY[fmt.name] = fmt


def get(name: str | Format) -> Format:
    """Return a registered format by name (a :class:`Format` passes through).

    Raises
    ------
    ValueError
        If the name is not registered.
    """
    if isinstance(name, Format):
        return name
    try:
        return _REGISTRY[name]
    except KeyError:
        raise ValueError(f"Unknown format {name!r}. Available: {available()}") from None


def available() -> list[str]:
    """Return the names of all registered formats."""
    return list(_REGISTRY)
