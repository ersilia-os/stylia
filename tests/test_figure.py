import pickle

import matplotlib as mpl
import pytest

import stylia


@pytest.mark.parametrize("shape", [(1, 1), (1, 3), (3, 1), (2, 3)])
def test_axis_manager_shapes(shape):
    fig, axs = stylia.create_figure(*shape)
    assert axs.shape == shape
    assert len(axs) == shape[0] * shape[1]
    assert list(axs) == list(fig.axes)
    last = axs[shape[0] - 1, shape[1] - 1]
    assert last is fig.axes[-1]
    assert axs.current_i == len(axs)


def test_next_follows_position():
    _, axs = stylia.create_figure(2, 2)
    axs[0, 1]
    assert axs.next() is axs.axs[1, 0]
    axs.restart()
    assert axs.next() is axs.axs[0, 0]
    for _ in range(3):
        axs.next()
    with pytest.raises(IndexError):
        axs.next()


def test_labels_survive_reaccess_and_no_placeholders():
    _, axs = stylia.create_figure()
    ax = axs[0]
    assert ax.get_xlabel() == ""
    stylia.label(ax, xlabel="x", ylabel="y", title="t", abc="A")
    ax = axs[0]
    assert (ax.get_xlabel(), ax.get_ylabel()) == ("x", "y")


def test_figure_size_follows_format():
    fig, _ = stylia.create_figure(width=0.5, height=0.5)
    assert fig.get_size_inches() == pytest.approx((7.09 * 0.5, 7.09 * 0.5))
    with stylia.context(format="slide"):
        fig, _ = stylia.create_figure()
        assert fig.get_size_inches() == pytest.approx((13.0, 13.0 * 0.3))


def test_create_figure_passes_kwargs():
    fig, axs = stylia.create_figure(1, 2, sharey=True, width_ratios=[2, 1])
    assert axs[0].get_shared_y_axes().joined(axs[0], axs[1])


def test_save_figure_targets_given_figure(tmp_path):
    fig1, _ = stylia.create_figure()
    fig2, axs2 = stylia.create_figure()
    axs2[0].plot([0, 1], [0, 1])
    out = tmp_path / "fig1.png"
    stylia.save_figure(out, fig=fig1, dpi=50)
    assert out.exists() and out.stat().st_size > 0
    stylia.save_figure(tmp_path / "current.pdf")
    assert (tmp_path / "current.pdf").exists()


@pytest.mark.parametrize("style, expected", [("ersilia", "#50285a"), ("article", "#000000")])
def test_bar_error_bars_follow_style(style, expected):
    with stylia.context(style=style):
        _, axs = stylia.create_figure(1, 2)
    bars = axs[0].bar(["a", "b"], [1, 2], yerr=[0.1, 0.2])
    hbars = axs[1].barh(["a", "b"], [1, 2], xerr=[0.1, 0.2])
    for container in (bars, hbars):
        line = container.errorbar.lines[2][0]
        assert mpl.colors.to_hex(line.get_color()[0]) == expected
    red = axs[0].bar(["c"], [1], yerr=[0.1], ecolor="red")
    assert mpl.colors.to_hex(red.errorbar.lines[2][0].get_color()[0]) == "#ff0000"


@pytest.mark.filterwarnings("ignore:Pickle, copy, and deepcopy:DeprecationWarning")
def test_styled_figure_pickles():
    fig, axs = stylia.create_figure()
    axs[0].bar(["a"], [1], yerr=[0.1])
    fig2 = pickle.loads(pickle.dumps(fig))
    fig2.axes[0].bar(["b"], [2], yerr=[0.1])
