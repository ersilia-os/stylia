import matplotlib as mpl
import pytest

import stylia


def test_set_format_changes_rc_and_constants():
    stylia.set_format("slide")
    assert stylia.get_format() == "slide"
    assert mpl.rcParams["axes.labelsize"] == stylia.SLIDE_FONTSIZE
    assert stylia.SIZE == 13.0
    assert stylia.FONTSIZE == 10
    assert stylia.MARKERSIZE == stylia.get_markersize() == 15
    stylia.set_format("print")
    assert stylia.SIZE == 7.09
    assert stylia.LINEWIDTH == 0.5


def test_set_style_changes_colors():
    stylia.set_style("ersilia")
    assert mpl.colors.to_hex(mpl.rcParams["text.color"]) == "#50285a"
    assert stylia.NamedColors is stylia.ErsiliaColors
    stylia.set_style("article")
    assert stylia.NamedColors is stylia.ArticleColors


def test_unknown_names_raise():
    with pytest.raises(ValueError):
        stylia.set_format("poster")
    with pytest.raises(ValueError):
        stylia.set_style("neon")


def test_context_restores_state_and_rc():
    before = dict(mpl.rcParams)
    with stylia.context(format="slide", style="ersilia"):
        assert stylia.get_format() == "slide"
        assert stylia.get_style() == "ersilia"
        assert stylia.FONTSIZE == 10
    assert stylia.get_format() == "print"
    assert stylia.get_style() == "article"
    assert dict(mpl.rcParams) == before


def test_reset_restores_matplotlib_defaults():
    stylia.reset()
    assert mpl.rcParams["font.sans-serif"] != stylia.theme.FONT_FAMILY
    stylia.use()
    assert mpl.rcParams["font.sans-serif"] == stylia.theme.FONT_FAMILY


def test_rc_params_is_pure():
    before = dict(mpl.rcParams)
    params = stylia.rc_params("slide", "ersilia")
    assert params["axes.labelsize"] == 10
    assert dict(mpl.rcParams) == before


def test_register_format_and_style():
    fmt = stylia.formats.PRINT.derive("single_column_test", width=3.5)
    stylia.register_format(fmt, overwrite=True)
    with stylia.context(format="single_column_test"):
        assert stylia.SIZE == 3.5
    with pytest.raises(ValueError):
        stylia.register_format(fmt)

    style = stylia.Style("mono_test", fg="#333333", cycle=("#000000",), named_palette="article")
    stylia.register_style(style, overwrite=True)
    with stylia.context(style="mono_test"):
        assert stylia.theme.get_fg_color() == "#333333"
    with pytest.raises(ValueError):
        stylia.register_style(stylia.Style("bad", "k", ("k",), named_palette="nope"))
