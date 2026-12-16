"""Regenerate stylia/mplstyle/*.mplstyle from the themes in stylia.theme."""

import stylia._mplstyle as m

for path in m.write():
    print(f"Wrote {path}")
