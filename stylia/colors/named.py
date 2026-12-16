"""Named colours: access palette colours by name, index or iteration."""

from __future__ import annotations

from collections.abc import Iterator

from .. import palettes
from ..utils import Color, hex_to_rgb, lighten_color, set_transparency


class NamedColors:
    """Colours of a named palette, as attributes in RGB.

    Subclasses set ``_palette`` to a key of :data:`stylia.palettes.NAMED`.
    ``stylia.NamedColors`` resolves to the subclass that matches the active
    style.

    Examples
    --------
    >>> nc = stylia.ArticleColors()
    >>> ax.scatter(x, y, color=nc.crimson)
    >>> ax.scatter(x, y, color=nc.get("cobalt", alpha=0.6))
    >>> first_three = nc[:3]
    """

    _palette: str = "article"

    def __init__(self) -> None:
        for name, hex_val in self._colors().items():
            setattr(self, name, hex_to_rgb(hex_val))

    @classmethod
    def _colors(cls) -> dict[str, str]:
        return palettes.NAMED[cls._palette][0]

    @classmethod
    def _order(cls) -> tuple[str, ...]:
        return palettes.NAMED[cls._palette][1]

    @property
    def hex(self) -> dict[str, str]:
        """Return all colours as a dict of hex strings."""
        return dict(self._colors())

    @property
    def names(self) -> list[str]:
        """Return colour names in palette order (neutrals excluded)."""
        return list(self._order())

    def get(
        self, color_name: str, alpha: float | None = None, lighten: float | None = None
    ) -> Color:
        """Return a colour by name, optionally lightened and/or transparent.

        Parameters
        ----------
        color_name : str
            Colour name, for example ``"crimson"``.
        alpha : float, optional
            Opacity in ``[0, 1]``.
        lighten : float, optional
            Lightening factor; see :func:`stylia.utils.lighten_color`.

        Returns
        -------
        tuple of float
            RGB or RGBA tuple.
        """
        color = getattr(self, color_name)
        if lighten is not None:
            color = lighten_color(color, factor=lighten)
        if alpha is not None:
            color = set_transparency(color, alpha)
        return color

    def __getitem__(self, idx: int | slice) -> Color | list[Color]:
        """Access colours by index or slice, in palette order."""
        order = self._order()
        if isinstance(idx, slice):
            return [getattr(self, name) for name in order[idx]]
        return getattr(self, order[idx])

    def __len__(self) -> int:
        return len(self._order())

    def __iter__(self) -> Iterator[Color]:
        """Yield colours in palette order (neutrals excluded)."""
        for name in self._order():
            yield getattr(self, name)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({', '.join(self._order())})"


class ArticleColors(NamedColors):
    """Publication palette with evocative colour names (crimson, cobalt, ...)."""

    _palette = "article"


class ErsiliaColors(NamedColors):
    """Official Ersilia brand colours (plum, purple, mint, ...)."""

    _palette = "ersilia"


_CLASSES: dict[str, type[NamedColors]] = {
    "article": ArticleColors,
    "ersilia": ErsiliaColors,
}


def register_named_palette(
    name: str, colors: dict[str, str], order: list[str] | tuple[str, ...] | None = None
) -> type[NamedColors]:
    """Register a named palette and return its :class:`NamedColors` class.

    Parameters
    ----------
    name : str
        Palette name, usable as ``Style(named_palette=name)``.
    colors : dict
        Mapping of colour name to hex code.
    order : sequence of str, optional
        Names used for indexing and iteration. Defaults to all names.

    Returns
    -------
    type
        A :class:`NamedColors` subclass bound to the new palette.
    """
    order = tuple(order) if order is not None else tuple(colors)
    missing = set(order) - set(colors)
    if missing:
        raise ValueError(f"Names in order but not in colors: {sorted(missing)}")
    palettes.NAMED[name] = (dict(colors), order)
    _CLASSES.pop(name, None)
    return named_colors_class(name)


def named_colors_class(palette: str) -> type[NamedColors]:
    """Return the :class:`NamedColors` subclass for a named palette.

    Raises
    ------
    ValueError
        If the palette is not registered.
    """
    if palette not in palettes.NAMED:
        raise ValueError(f"Unknown named palette {palette!r}. Available: {list(palettes.NAMED)}")
    if palette not in _CLASSES:
        cls_name = "".join(p.capitalize() for p in palette.split("_")) + "Colors"
        _CLASSES[palette] = type(cls_name, (NamedColors,), {"_palette": palette})
    return _CLASSES[palette]
