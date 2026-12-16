import matplotlib as mpl
import matplotlib.pyplot as plt
import pytest

import stylia
from stylia import _mplstyle


def test_mplstyle_files_up_to_date():
    for fname, text in _mplstyle.render().items():
        assert (_mplstyle.STYLE_DIR / fname).read_text() == text, (
            f"{fname} is stale; run python scripts/build_styles.py"
        )


@pytest.mark.parametrize("fmt", ["print", "slide"])
@pytest.mark.parametrize("style", ["article", "ersilia"])
def test_mplstyle_round_trip(fmt, style):
    expected = stylia.rc_params(fmt, style)
    with mpl.rc_context():
        mpl.rcdefaults()
        plt.style.use([f"stylia.mplstyle.{fmt}", f"stylia.mplstyle.{style}"])
        for key, value in expected.items():
            got = mpl.rcParams[key]
            value = mpl.rcParams.validate[key](value)
            if key == "axes.prop_cycle":
                got = [mpl.colors.to_hex(c) for c in got.by_key()["color"]]
                value = [mpl.colors.to_hex(c) for c in value.by_key()["color"]]
            elif "color" in key and isinstance(value, str) and value != "none":
                got, value = mpl.colors.to_hex(got), mpl.colors.to_hex(value)
            assert got == value, key
