"""Register the fonts bundled with stylia with matplotlib's font manager."""

from __future__ import annotations

from pathlib import Path

from matplotlib import font_manager

FONTS_DIR = Path(__file__).parent / "fonts"
_registered = False


def register_fonts() -> list[Path]:
    """Add the bundled ``.ttf``/``.otf`` files to matplotlib (idempotent).

    This does not touch matplotlib's font cache on disk.

    Returns
    -------
    list of pathlib.Path
        The font files registered by this call (empty if already done).
    """
    global _registered
    if _registered or not FONTS_DIR.is_dir():
        return []
    files = sorted(p for p in FONTS_DIR.iterdir() if p.suffix.lower() in (".ttf", ".otf"))
    for path in files:
        font_manager.fontManager.addfont(str(path))
    _registered = True
    return files
