"""Continuous colormaps that fit to data and map values to colours.

Four families are provided, each with presets defined in
:mod:`stylia.palettes`:

- :class:`FadingColormap`: sequential, near-white to one hue.
- :class:`DivergingColormap`: two hues through a light centre.
- :class:`SpectralColormap`: several hues, warm to cool.
- :class:`CyclicColormap`: wraps back to its start, for phases and angles.

Every preset is also registered with matplotlib as ``"stylia.<name>"`` (and
``"stylia.<name>_r"``), so it can be used directly, for example
``ax.imshow(img, cmap="stylia.plum")``.
"""

from __future__ import annotations

import random
from typing import ClassVar

import matplotlib as mpl
import numpy as np
from matplotlib import colors as mcolors

from .. import palettes
from ..utils import Color, lighten_color, set_transparency
from ._quantile import QuantileTransform

CONTINUOUS_CMAP_PERCENTILE_CUTS = (1, 99)


def _make_cmap(colors: list[str], name: str) -> mcolors.LinearSegmentedColormap:
    return mcolors.LinearSegmentedColormap.from_list(name, colors, N=256)


def _registered_name(family: str, preset: str) -> str:
    # Spectral and cyclic presets share names ("npg", "ersilia"), so qualify them.
    if family in ("spectral", "cyclic"):
        return f"stylia.{preset}_{family}"
    return f"stylia.{preset}"


def register_cmaps() -> None:
    """Register every stylia colormap preset with matplotlib (idempotent)."""
    for family, stops in _FAMILIES.items():
        for preset, colors in stops.items():
            name = _registered_name(family, preset)
            if name in mpl.colormaps:
                continue
            cmap = _make_cmap(colors, name)
            mpl.colormaps.register(cmap, name=name)
            mpl.colormaps.register(cmap.reversed(), name=f"{name}_r")


_FAMILIES = {
    "sequential": palettes.SEQUENTIAL,
    "diverging": palettes.DIVERGING,
    "spectral": palettes.SPECTRAL,
    "cyclic": palettes.CYCLIC,
}


class _ColormapBase:
    _FAMILY: ClassVar[str] = ""
    _DEFAULT: ClassVar[str] = ""

    def __init__(
        self,
        name: str | mcolors.Colormap | None = None,
        transformation: str | None = "uniform",
        ascending: bool = True,
    ) -> None:
        if name is None:
            name = self._DEFAULT
        if isinstance(name, str):
            presets = _FAMILIES[self._FAMILY]
            if name not in presets:
                raise ValueError(f"Unknown colormap '{name}'. Available: {list(presets)}")
            self.name = name
            self.cmap = _make_cmap(presets[name], _registered_name(self._FAMILY, name))
        else:
            self.name = getattr(name, "name", "custom")
            self.cmap = name
        self.transformation = transformation
        self.ascending = ascending
        self.transformer: QuantileTransform | None = None

    @classmethod
    def available(cls) -> list[str]:
        """Return the names of the presets in this family."""
        return list(_FAMILIES[cls._FAMILY])

    @property
    def mpl_name(self) -> str:
        """Name under which this preset is registered in matplotlib."""
        return _registered_name(self._FAMILY, self.name)

    def as_matplotlib(self) -> mcolors.Colormap:
        """Return the underlying matplotlib colormap."""
        return self.cmap

    def fit(self, data: np.ndarray) -> _ColormapBase:
        """Learn the value range (and optional quantile transform) from data.

        Parameters
        ----------
        data : array-like
            Values that will later be coloured.

        Returns
        -------
        self
        """
        data = np.asarray(data, dtype=float)
        if not self.ascending:
            data = -data
        lo, hi = CONTINUOUS_CMAP_PERCENTILE_CUTS
        if self.transformation is not None:
            self.transformer = QuantileTransform(self.transformation).fit(data)
            if self.transformation == "uniform":
                self.vmin, self.vmax = 0, 1
            else:
                values = self.transformer.transform(data)
                self.vmin, self.vmax = np.percentile(values, lo), np.percentile(values, hi)
        else:
            self.transformer = None
            self.vmin, self.vmax = np.percentile(data, lo), np.percentile(data, hi)
        self.color_normalizer = mcolors.Normalize(vmin=self.vmin, vmax=self.vmax)
        return self

    def transform(
        self, data: np.ndarray, alpha: float | None = None, lighten: float | None = None
    ) -> list[Color]:
        """Map values to RGBA colours using the fitted range.

        Parameters
        ----------
        data : array-like
            Values to colour.
        alpha : float, optional
            Opacity applied to every colour.
        lighten : float, optional
            Lightening factor; see :func:`stylia.utils.lighten_color`.

        Returns
        -------
        list of tuple
            RGBA tuples, one per value.
        """
        data = np.asarray(data, dtype=float)
        if not self.ascending:
            data = -data
        if self.transformer is not None:
            values = self.transformer.transform(data)
        else:
            values = data.ravel()
        result = [tuple(c) for c in self.cmap(self.color_normalizer(values))]
        if lighten is not None:
            result = [lighten_color(c, factor=lighten) for c in result]
        if alpha is not None:
            result = [set_transparency(c, alpha) for c in result]
        return result

    def fit_transform(self, data: np.ndarray, **kwargs) -> list[Color]:
        """Fit to ``data`` and return its colours. See :meth:`transform`."""
        return self.fit(data).transform(data, **kwargs)

    def sample(self, n: int, shuffle: bool = False) -> list[Color]:
        """Return ``n`` colours evenly spaced along the colormap."""
        values = list(np.linspace(0, 1, n))
        if shuffle:
            random.shuffle(values)
        return [self.cmap(v) for v in values]


class FadingColormap(_ColormapBase):
    """Sequential colormap fading from near-white to a single hue.

    Presets: ``crimson`` (default), ``cobalt``, ``turquoise``, ``orchid``,
    ``lime``, ``plum`` (Ersilia).

    Parameters
    ----------
    name : str or matplotlib.colors.Colormap, optional
        Preset name, or any matplotlib colormap.
    transformation : {"uniform", "normal", None}, optional
        Quantile-normalise data before mapping.
    ascending : bool, optional
        If ``False``, reverse the mapping direction.

    Examples
    --------
    >>> cm = FadingColormap("cobalt")
    >>> colors = cm.fit(data).transform(data)
    """

    _FAMILY = "sequential"
    _DEFAULT = "crimson"

    def __init__(self, name=_DEFAULT, transformation="uniform", ascending=True):
        super().__init__(name, transformation, ascending)


class SpectralColormap(_ColormapBase):
    """Multi-hue colormap walking through palette hues, warm to cool.

    Presets: ``npg`` (default), ``ersilia``. See :class:`FadingColormap` for
    parameters.
    """

    _FAMILY = "spectral"
    _DEFAULT = "npg"

    def __init__(self, name=_DEFAULT, transformation="uniform", ascending=True):
        super().__init__(name, transformation, ascending)


class DivergingColormap(_ColormapBase):
    """Diverging colormap with two hues through a light centre.

    Presets: ``crimson_cobalt`` (default), ``amber_periwinkle``,
    ``plum_mint`` (Ersilia), ``purple_orange`` (Ersilia). See
    :class:`FadingColormap` for parameters.
    """

    _FAMILY = "diverging"
    _DEFAULT = "crimson_cobalt"

    def __init__(self, name=_DEFAULT, transformation="uniform", ascending=True):
        super().__init__(name, transformation, ascending)


class CyclicColormap(_ColormapBase):
    """Cyclic colormap for phase or angle data, wrapping smoothly.

    Presets: ``npg`` (default), ``ersilia``. See :class:`FadingColormap` for
    parameters.
    """

    _FAMILY = "cyclic"
    _DEFAULT = "npg"

    def __init__(self, name=_DEFAULT, transformation="uniform", ascending=True):
        super().__init__(name, transformation, ascending)
