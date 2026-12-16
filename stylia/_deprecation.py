"""Helpers for deprecated names kept for backward compatibility."""

from __future__ import annotations

import warnings
from typing import Any

#: Old name -> (module path, new name). ``None`` means removed without replacement.
DEPRECATED_ALIASES: dict[str, tuple[str, str] | None] = {
    "ContinuousColormap": ("stylia.colors.colormaps", "FadingColormap"),
    "ContinuousColorMap": ("stylia.colors.colormaps", "FadingColormap"),
    "Palette": ("stylia.colors.categorical", "CategoricalPalette"),
    "CategoricalColorMap": ("stylia.colors.categorical", "CategoricalPalette"),
    "NamedColorMaps": None,
}


def resolve(name: str, module: str) -> Any:
    """Return the replacement for a deprecated name, with a warning.

    Raises
    ------
    AttributeError
        If ``name`` is not a deprecated alias.
    """
    if name not in DEPRECATED_ALIASES:
        raise AttributeError(f"module {module!r} has no attribute {name!r}")
    target = DEPRECATED_ALIASES[name]
    if target is None:
        warnings.warn(
            f"{module}.{name} was removed; use FadingColormap, DivergingColormap, "
            "SpectralColormap or CyclicColormap.",
            DeprecationWarning,
            stacklevel=3,
        )
        return None
    import importlib

    mod_path, new = target
    warnings.warn(
        f"{module}.{name} is deprecated; use stylia.{new} instead.",
        DeprecationWarning,
        stacklevel=3,
    )
    return getattr(importlib.import_module(mod_path), new)
