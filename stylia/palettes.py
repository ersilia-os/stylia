"""Colour data for stylia: the single source of truth for every hex code.

This module holds plain data only (no matplotlib objects), so it can be
imported anywhere without side effects. Everything else in stylia—named
colours, categorical palettes, colormaps, rcParams and ``.mplstyle``
files—is derived from the dictionaries below.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Named palettes
# ---------------------------------------------------------------------------
# Each named palette maps a colour name to a hex code. The accompanying
# ``*_ORDER`` tuple lists the names used for indexing and iteration
# (neutrals such as white and black are excluded).

ARTICLE: dict[str, str] = {
    "crimson": "#E63946",  # vivid red
    "tangerine": "#F4845F",  # warm orange
    "amber": "#FCBF49",  # golden yellow
    "lime": "#6BBF59",  # fresh green
    "turquoise": "#2EC4B6",  # teal-cyan
    "cobalt": "#457B9D",  # steel blue
    "periwinkle": "#6C5CE7",  # blue-violet
    "orchid": "#B05CC8",  # purple-pink
    "fuchsia": "#E91E8C",  # hot magenta
    "silver": "#A0A0A0",  # neutral grey
    "white": "#FFFFFF",
    "black": "#2C3E50",  # soft off-black
}

# Ordered around the hue wheel so the sequence also works as a spectral map.
ARTICLE_ORDER: tuple[str, ...] = (
    "crimson",
    "tangerine",
    "amber",
    "lime",
    "turquoise",
    "cobalt",
    "periwinkle",
    "orchid",
    "fuchsia",
    "silver",
)

# Official Ersilia brand palette (Ersilia brand guidelines).
ERSILIA: dict[str, str] = {
    "plum": "#50285A",  # primary
    "purple": "#AA96FA",  # accent
    "mint": "#BEE6B4",
    "blue": "#8CC8FA",
    "yellow": "#FAD782",
    "pink": "#DCA0DC",
    "orange": "#FAA08C",
    "gray": "#D2D2D0",
    "white": "#FFFFFF",
    "black": "#2C3E50",  # soft off-black
}

ERSILIA_ORDER: tuple[str, ...] = (
    "plum",
    "purple",
    "mint",
    "blue",
    "yellow",
    "pink",
    "orange",
    "gray",
)

#: Registry of named palettes: ``name -> (colours, order)``.
NAMED: dict[str, tuple[dict[str, str], tuple[str, ...]]] = {
    "article": (ARTICLE, ARTICLE_ORDER),
    "ersilia": (ERSILIA, ERSILIA_ORDER),
}

# ---------------------------------------------------------------------------
# Categorical palettes
# ---------------------------------------------------------------------------

#: Ersilia colours ordered for maximum contrast between adjacent categories.
ERSILIA_CONTRAST_ORDER: tuple[str, ...] = (
    "plum",
    "mint",
    "purple",
    "orange",
    "blue",
    "yellow",
    "pink",
    "gray",
)

#: Registry of categorical palettes: ``name -> list of hex codes``.
CATEGORICAL: dict[str, list[str]] = {
    "ersilia": [ERSILIA[n] for n in ERSILIA_CONTRAST_ORDER],
    "npg": [ARTICLE[n] for n in ARTICLE_ORDER],
    # Okabe–Ito: colourblind-safe, widely used in Nature / Science.
    "okabe": [
        "#E69F00",
        "#56B4E9",
        "#009E73",
        "#F0E442",
        "#0072B2",
        "#D55E00",
        "#CC79A7",
        "#999999",
    ],
    # Paul Tol "Bright": colourblind-safe for up to 7 categories.
    "tol": ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"],
    # Flat pastels: subtle, for backgrounds or low-emphasis categories.
    "pastel": [
        "#AEC6CF",
        "#FFD1DC",
        "#B5EAD7",
        "#FFDAC1",
        "#C7CEEA",
        "#E2F0CB",
        "#F3E5F5",
        "#FFF9C4",
    ],
}

# ---------------------------------------------------------------------------
# Colormap colour stops
# ---------------------------------------------------------------------------

_A, _E = ARTICLE, ERSILIA

#: Sequential maps: near-white tint -> full hue.
SEQUENTIAL: dict[str, list[str]] = {
    "crimson": ["#FDECEA", _A["crimson"]],
    "cobalt": ["#E3ECF4", _A["cobalt"]],
    "turquoise": ["#E0F8F7", _A["turquoise"]],
    "orchid": ["#F5E8FA", _A["orchid"]],
    "lime": ["#EDF6E9", _A["lime"]],
    "plum": ["#F0EBF1", _E["plum"]],
}

#: Diverging maps: two hues through a near-white centre.
DIVERGING: dict[str, list[str]] = {
    "crimson_cobalt": [_A["crimson"], "#F8F8F8", _A["cobalt"]],
    "amber_periwinkle": [_A["amber"], "#FAFAFA", _A["periwinkle"]],
    "plum_mint": [_E["plum"], "#FAFAFA", _E["mint"]],
    "purple_orange": [_E["purple"], "#FAFAFA", _E["orange"]],
}

#: Spectral maps: warm -> cool through the hue wheel, no wrap.
SPECTRAL: dict[str, list[str]] = {
    "npg": [_A[n] for n in ("crimson", "amber", "turquoise", "periwinkle", "fuchsia")],
    "ersilia": [_E[n] for n in ("orange", "yellow", "mint", "blue", "purple")],
}

#: Cyclic maps: evenly spaced hues, first stop repeated at the end.
CYCLIC: dict[str, list[str]] = {
    "npg": [_A[n] for n in ("crimson", "tangerine", "lime", "turquoise", "orchid", "crimson")],
    "ersilia": [_E[n] for n in ("orange", "yellow", "mint", "blue", "purple", "pink", "orange")],
}

#: Neutral colours used for structural elements.
GRID_COLOR = "#DDDDDD"
