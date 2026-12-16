import os
import subprocess
import sys


def test_import_has_no_destructive_side_effects(tmp_path):
    cache = tmp_path / "mplcache"
    cache.mkdir()
    sentinel = cache / "keep.txt"
    sentinel.write_text("x")
    code = (
        "import os; before = os.environ.get('LC_CTYPE'); import stylia; "
        "assert os.environ.get('LC_CTYPE') == before"
    )
    env = {**os.environ, "MPLCONFIGDIR": str(cache), "MPLBACKEND": "Agg"}
    env.pop("LC_CTYPE", None)
    subprocess.run([sys.executable, "-c", code], check=True, env=env)
    assert sentinel.exists()


def test_version():
    import stylia

    assert isinstance(stylia.__version__, str)


def test_legacy_import_paths():
    from stylia.colors.colors import ArticleColors, FadingColormap  # noqa: F401
    from stylia.config import get_format, set_format, set_style  # noqa: F401
    from stylia.figure.figure import label  # noqa: F401
    from stylia.vars import FONTSIZE, SLIDE_FONTSIZE  # noqa: F401
