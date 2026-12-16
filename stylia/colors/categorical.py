"""Categorical palettes: distinct colours for discrete groups."""

from __future__ import annotations

import random
from collections.abc import Iterator, Sequence

import numpy as np
from matplotlib import colors as mcolors

from .. import palettes
from ..utils import Color, hex_to_rgb


class CategoricalPalette:
    """A cycling palette of distinct colours for categorical data.

    Presets: ``npg`` (10 colours, default), ``ersilia`` (8), ``okabe`` (8,
    colourblind-safe), ``tol`` (7, colourblind-safe), ``pastel`` (8). Add
    your own with :meth:`register`.

    Parameters
    ----------
    palette : str or sequence
        Preset name, or an explicit list of hex strings or RGB tuples.
    shuffle : bool, optional
        Randomise the colour order on construction.

    Examples
    --------
    >>> pal = CategoricalPalette("npg")
    >>> colors = pal.get(5)
    >>> color = pal.next()
    """

    # Perceptual luminance weights for distances in RGB space.
    _W = np.array([0.299, 0.587, 0.114])

    def __init__(self, palette: str | Sequence = "npg", shuffle: bool = False) -> None:
        if isinstance(palette, str):
            if palette not in palettes.CATEGORICAL:
                raise ValueError(f"Unknown palette '{palette}'. Choose from: {self.available()}")
            raw = palettes.CATEGORICAL[palette]
        else:
            raw = list(palette)
        self.colors: list[Color] = [hex_to_rgb(c) if isinstance(c, str) else tuple(c) for c in raw]
        if shuffle:
            random.shuffle(self.colors)
        self._cur = 0

    def get(self, n: int) -> list[Color]:
        """Return ``n`` maximally distinguishable colours.

        For ``n`` up to the palette size, colours are chosen by greedy
        farthest-point selection in perceptually weighted RGB space. For
        larger ``n``, the palette is treated as a continuous colormap and
        sampled at ``n`` evenly spaced points.

        Parameters
        ----------
        n : int
            Number of colours.

        Returns
        -------
        list of tuple
            RGB tuples.
        """
        if n <= len(self.colors):
            return self._greedy_farthest(n)
        return self._interpolated(n)

    def _greedy_farthest(self, n: int) -> list[Color]:
        if n <= 0:
            return []
        pts = np.array([c[:3] for c in self.colors])
        selected = [0]
        for _ in range(n - 1):
            remaining = [i for i in range(len(pts)) if i not in selected]
            dists = [
                min(np.sqrt(np.sum(self._W * (pts[i] - pts[j]) ** 2)) for j in selected)
                for i in remaining
            ]
            selected.append(remaining[int(np.argmax(dists))])
        return [self.colors[i] for i in selected]

    def _interpolated(self, n: int) -> list[Color]:
        cmap = mcolors.LinearSegmentedColormap.from_list("_pal", self.colors, N=256)
        return [cmap(v)[:3] for v in np.linspace(0, 1, n)]

    def next(self) -> Color:
        """Return the next colour, cycling back to the start when exhausted."""
        color = self.colors[self._cur % len(self.colors)]
        self._cur += 1
        return color

    def reset(self) -> None:
        """Restart :meth:`next` from the first colour."""
        self._cur = 0

    def as_cmap(self) -> mcolors.ListedColormap:
        """Return the palette as a matplotlib ``ListedColormap``."""
        return mcolors.ListedColormap(self.colors)

    def __len__(self) -> int:
        return len(self.colors)

    def __iter__(self) -> Iterator[Color]:
        return iter(self.colors)

    @staticmethod
    def available() -> list[str]:
        """Return the names of all registered presets."""
        return list(palettes.CATEGORICAL)

    @staticmethod
    def register(name: str, colors: Sequence[str], overwrite: bool = False) -> None:
        """Register a new categorical preset.

        Parameters
        ----------
        name : str
            Preset name.
        colors : sequence of str
            Hex codes.
        overwrite : bool, optional
            Replace an existing preset of the same name.
        """
        if name in palettes.CATEGORICAL and not overwrite:
            raise ValueError(f"Palette {name!r} already exists; pass overwrite=True")
        palettes.CATEGORICAL[name] = list(colors)
