"""Numpy-only quantile transform, compatible with scikit-learn's QuantileTransformer.

Reimplemented here so stylia does not depend on scikit-learn for a single
preprocessing step. Results match ``QuantileTransformer`` (dense input, no
subsampling) to floating-point precision. The default percentile method,
``"linear"``, is the one scikit-learn used up to version 1.9 (1.10 switched to
``"averaged_inverted_cdf"``).
"""

from __future__ import annotations

from statistics import NormalDist

import numpy as np

_BOUNDS_THRESHOLD = 1e-7
_NORMAL = NormalDist()
_CLIP = _NORMAL.inv_cdf(_BOUNDS_THRESHOLD - np.spacing(1))


class QuantileTransform:
    """Map 1-D data to a uniform or normal distribution through its quantiles.

    Parameters
    ----------
    output_distribution : {"uniform", "normal"}
        Target distribution.
    n_quantiles : int, optional
        Maximum number of quantiles used to estimate the empirical CDF.
    method : str, optional
        Percentile method passed to :func:`numpy.nanpercentile`.
    """

    def __init__(
        self,
        output_distribution: str = "uniform",
        n_quantiles: int = 1000,
        method: str = "linear",
    ) -> None:
        if output_distribution not in ("uniform", "normal"):
            raise ValueError("output_distribution must be 'uniform' or 'normal'")
        self.output_distribution = output_distribution
        self.n_quantiles = n_quantiles
        self.method = method

    def fit(self, data: np.ndarray) -> QuantileTransform:
        """Estimate the quantiles of ``data``.

        Parameters
        ----------
        data : array-like
            1-D data.

        Returns
        -------
        QuantileTransform
            The fitted transform.
        """
        data = np.asarray(data, dtype=float).ravel()
        n = max(1, min(self.n_quantiles, data.size))
        self.references_ = np.linspace(0, 1, n)
        self.quantiles_ = np.nanpercentile(data, self.references_ * 100, method=self.method)
        # Guard against tiny non-monotonic steps from floating-point error.
        self.quantiles_ = np.maximum.accumulate(self.quantiles_)
        return self

    def transform(self, data: np.ndarray) -> np.ndarray:
        """Map ``data`` through the fitted quantiles.

        Parameters
        ----------
        data : array-like
            1-D data.

        Returns
        -------
        numpy.ndarray
            Transformed values, in ``[0, 1]`` for ``"uniform"`` or clipped
            standard-normal scores for ``"normal"``.
        """
        x = np.asarray(data, dtype=float).ravel().copy()
        q, ref = self.quantiles_, self.references_
        with np.errstate(invalid="ignore"):
            if self.output_distribution == "normal":
                lower = x - _BOUNDS_THRESHOLD < q[0]
                upper = x + _BOUNDS_THRESHOLD > q[-1]
            else:
                lower = x == q[0]
                upper = x == q[-1]
        finite = ~np.isnan(x)
        xf = x[finite]
        # Average forward and backward interpolation so repeated quantiles
        # map to the middle of their range.
        x[finite] = 0.5 * (np.interp(xf, q, ref) - np.interp(-xf, -q[::-1], -ref[::-1]))
        x[upper] = 1
        x[lower] = 0
        if self.output_distribution == "normal":
            out = np.full_like(x, np.nan)
            ok = finite & (x > 0) & (x < 1)
            out[ok] = [_NORMAL.inv_cdf(v) for v in x[ok]]
            out[finite & (x <= 0)] = -np.inf
            out[finite & (x >= 1)] = np.inf
            x = np.clip(out, _CLIP, -_CLIP)
        return x
