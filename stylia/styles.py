"""Visual styles: foreground colour, colour cycle and named palette.

A :class:`Style` describes the look of a figure, independent of its size.
Two styles ship with stylia (``"article"`` and ``"ersilia"``); register your
own with :func:`register_style`.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import palettes


@dataclass(frozen=True)
class Style:
    """Colours for one visual identity.

    Parameters
    ----------
    name : str
        Identifier used by :func:`stylia.set_style`.
    fg : str
        Colour of text, axes, ticks and spines.
    cycle : tuple of str
        Default colour cycle (hex codes).
    named_palette : str
        Key in :data:`stylia.palettes.NAMED` that ``stylia.NamedColors``
        resolves to under this style.
    grid_color : str, optional
        Colour of grid lines.
    """

    name: str
    fg: str
    cycle: tuple[str, ...]
    named_palette: str
    grid_color: str = palettes.GRID_COLOR


ARTICLE = Style(
    name="article",
    fg="black",
    cycle=tuple(palettes.CATEGORICAL["npg"]),
    named_palette="article",
)

ERSILIA = Style(
    name="ersilia",
    fg=palettes.ERSILIA["plum"],
    cycle=tuple(palettes.CATEGORICAL["ersilia"]),
    named_palette="ersilia",
)

_REGISTRY: dict[str, Style] = {ARTICLE.name: ARTICLE, ERSILIA.name: ERSILIA}


def register_style(style: Style, overwrite: bool = False) -> None:
    """Register a style so it can be selected with :func:`stylia.set_style`.

    Parameters
    ----------
    style : Style
        The style to register.
    overwrite : bool, optional
        Replace an existing style with the same name. Default ``False``.

    Raises
    ------
    ValueError
        If the name exists and ``overwrite`` is ``False``, or if the style's
        ``named_palette`` is not registered in :data:`stylia.palettes.NAMED`.
    """
    if style.name in _REGISTRY and not overwrite:
        raise ValueError(f"Style {style.name!r} already exists; pass overwrite=True")
    if style.named_palette not in palettes.NAMED:
        raise ValueError(
            f"Unknown named palette {style.named_palette!r}. Available: {list(palettes.NAMED)}"
        )
    _REGISTRY[style.name] = style


def get(name: str | Style) -> Style:
    """Return a registered style by name (a :class:`Style` passes through).

    Raises
    ------
    ValueError
        If the name is not registered.
    """
    if isinstance(name, Style):
        return name
    try:
        return _REGISTRY[name]
    except KeyError:
        raise ValueError(f"Unknown style {name!r}. Available: {available()}") from None


def available() -> list[str]:
    """Return the names of all registered styles."""
    return list(_REGISTRY)
