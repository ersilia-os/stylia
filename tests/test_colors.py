import matplotlib as mpl
import numpy as np
import pytest

import stylia
from stylia.colors._quantile import QuantileTransform


def test_named_colors_api():
    nc = stylia.ArticleColors()
    assert nc.crimson == pytest.approx(mpl.colors.to_rgb("#E63946"))
    assert len(nc) == 10 and len(list(nc)) == 10
    assert nc[0] == nc.crimson and nc[:2] == [nc.crimson, nc.tangerine]
    assert len(nc.get("cobalt", alpha=0.5)) == 4
    assert stylia.ErsiliaColors().hex["plum"] == "#50285A"


def test_register_named_palette():
    cls = stylia.register_named_palette("test_pal", {"a": "#000000", "b": "#FFFFFF"})
    assert cls().a == (0.0, 0.0, 0.0)


def test_categorical_palette():
    pal = stylia.CategoricalPalette("okabe")
    assert len(pal.get(3)) == 3
    assert len(pal.get(20)) == 20
    assert pal.next() == pal.colors[0]
    with pytest.raises(ValueError):
        stylia.CategoricalPalette("nope")


def test_fading_default_is_crimson():
    assert stylia.FadingColormap().name == "crimson"


def test_colormaps_registered_with_matplotlib():
    for name in (
        "stylia.plum",
        "stylia.crimson_cobalt",
        "stylia.npg_spectral",
        "stylia.ersilia_cyclic",
        "stylia.plum_r",
    ):
        assert name in mpl.colormaps
    assert stylia.FadingColormap("plum").mpl_name == "stylia.plum"


@pytest.mark.parametrize("transformation", ["uniform", "normal", None])
@pytest.mark.parametrize("ascending", [True, False])
def test_colormap_transform(transformation, ascending):
    data = np.random.default_rng(0).lognormal(size=200)
    cm = stylia.DivergingColormap(transformation=transformation, ascending=ascending)
    colors = cm.fit_transform(data)
    assert len(colors) == 200 and all(len(c) == 4 for c in colors)


@pytest.mark.parametrize("dist", ["uniform", "normal"])
def test_quantile_matches_sklearn(dist):
    sklearn = pytest.importorskip("sklearn")
    sk = pytest.importorskip("sklearn.preprocessing")
    rng = np.random.default_rng(1)
    data = np.concatenate([rng.lognormal(size=3000), [1.0] * 50])
    test = np.concatenate([data[:500], [-10, 1e6, np.nan]])
    ref = sk.QuantileTransformer(n_quantiles=1000, output_distribution=dist).fit(
        data.reshape(-1, 1)
    )
    expected = ref.transform(test.reshape(-1, 1)).ravel()
    sk_version = tuple(int(v) for v in sklearn.__version__.split(".")[:2])
    method = "averaged_inverted_cdf" if sk_version >= (1, 10) else "linear"
    got = QuantileTransform(dist, method=method).fit(data).transform(test)
    np.testing.assert_allclose(got, expected, atol=1e-9, equal_nan=True)


def test_deprecated_aliases_warn():
    with pytest.warns(DeprecationWarning):
        assert stylia.ContinuousColormap is stylia.FadingColormap
    with pytest.warns(DeprecationWarning):
        from stylia.colors.colors import Palette
    assert Palette is stylia.CategoricalPalette
    with pytest.raises(AttributeError):
        stylia.does_not_exist  # noqa: B018
