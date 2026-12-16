"""Backward-compatible constants for the built-in formats.

These values are fixed snapshots of :data:`stylia.formats.PRINT` and
:data:`stylia.formats.SLIDE`. Prefer ``stylia.SIZE``, ``stylia.FONTSIZE``,
etc., which follow the active format, or ``stylia.get_format_spec()``.
"""

from .formats import PRINT as _P
from .formats import SLIDE as _S

SIZE = _P.width
SLIDE_SIZE = _S.width

FONTSIZE_SMALL = _P.fontsize_small
FONTSIZE = _P.fontsize
FONTSIZE_BIG = _P.fontsize_big
SLIDE_FONTSIZE_SMALL = _S.fontsize_small
SLIDE_FONTSIZE = _S.fontsize
SLIDE_FONTSIZE_BIG = _S.fontsize_big

MARKERSIZE_SMALL = _P.markersize_small
MARKERSIZE = _P.markersize
MARKERSIZE_BIG = _P.markersize_big
SLIDE_MARKERSIZE_SMALL = _S.markersize_small
SLIDE_MARKERSIZE = _S.markersize
SLIDE_MARKERSIZE_BIG = _S.markersize_big

LINEWIDTH = _P.linewidth
LINEWIDTH_THICK = _P.linewidth_thick
SLIDE_LINEWIDTH = _S.linewidth
SLIDE_LINEWIDTH_THICK = _S.linewidth_thick
