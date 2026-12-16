import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

import stylia  # noqa: E402


@pytest.fixture(autouse=True)
def _default_theme():
    stylia.use("print", "article")
    yield
    plt.close("all")
    stylia.use("print", "article")
