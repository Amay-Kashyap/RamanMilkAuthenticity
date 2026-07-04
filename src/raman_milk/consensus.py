from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.interpolate import BSpline, make_lsq_spline


def _matrix(df: pd.DataFrame, shift_column: str = "Raman Shift") -> np.ndarray:
    return df.drop(columns=[shift_column], errors="ignore").apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def arithmetic_mean(df: pd.DataFrame, shift_column: str = "Raman Shift") -> np.ndarray:
    return np.nanmean(_matrix(df, shift_column), axis=1)


def robust_median_centre(df: pd.DataFrame, shift_column: str = "Raman Shift") -> np.ndarray:
    return np.nanmedian(_matrix(df, shift_column), axis=1)


def geometric_median(
    df: pd.DataFrame,
    shift_column: str = "Raman Shift",
    tolerance: float = 1e-6,
    max_iter: int = 500,
) -> np.ndarray:
    """Compute the Weiszfeld geometric median across spectra columns."""
    spectra = _matrix(df, shift_column).T
    spectra = spectra[np.isfinite(spectra).all(axis=1)]
    if spectra.size == 0:
        raise ValueError("No complete spectra columns are available for geometric median.")

    estimate = np.nanmedian(spectra, axis=0)
    for _ in range(max_iter):
        distances = np.linalg.norm(spectra - estimate, axis=1)
        distances = np.maximum(distances, tolerance)
        next_estimate = (spectra / distances[:, None]).sum(axis=0) / (1.0 / distances).sum()
        if np.linalg.norm(next_estimate - estimate) < tolerance:
            return next_estimate
        estimate = next_estimate
    return estimate


def consensus_table(df: pd.DataFrame, shift_column: str = "Raman Shift") -> pd.DataFrame:
    """Build the core consensus spectra table used by downstream scoring."""
    shifts = df[shift_column].to_numpy()
    return pd.DataFrame(
        {
            "Raman Shift": shifts,
            "Arithmetic Mean": arithmetic_mean(df, shift_column),
            "Robust Median Centre": robust_median_centre(df, shift_column),
            "B-spline Mean": bspline_mean(df, shift_column),
            "Geometric Median": geometric_median(df, shift_column),
        }
    )


def bspline_mean(
    df: pd.DataFrame,
    shift_column: str = "Raman Shift",
    n_knots: int = 40,
    degree: int = 3,
) -> np.ndarray:
    """Fit each spectrum with a B-spline and average the fitted curves."""
    x = pd.to_numeric(df[shift_column], errors="coerce").to_numpy(dtype=float)
    spectra = _matrix(df, shift_column)
    interior = np.linspace(x.min(), x.max(), n_knots)
    knots = np.r_[[x.min()] * degree, interior, [x.max()] * degree]
    fitted = []
    for idx in range(spectra.shape[1]):
        y = spectra[:, idx]
        mask = np.isfinite(x) & np.isfinite(y)
        if mask.sum() <= degree + 2:
            continue
        spline = make_lsq_spline(x[mask], y[mask], knots, k=degree)
        fitted.append(BSpline(spline.t, spline.c, spline.k)(x))
    if not fitted:
        raise ValueError("No spectra could be fit with the requested B-spline settings.")
    return np.nanmean(np.vstack(fitted), axis=0)


def wasserstein_barycenter(
    df: pd.DataFrame,
    shift_column: str = "Raman Shift",
    step: int = 5,
    reg: float = 1e-4,
) -> np.ndarray:
    """Compute a Sinkhorn Wasserstein barycenter when POT is installed."""
    try:
        import ot
    except ImportError as exc:
        raise ImportError("Install POT to use wasserstein_barycenter: pip install POT") from exc

    x = pd.to_numeric(df[shift_column], errors="coerce").to_numpy(dtype=float)
    spectra = _matrix(df, shift_column)
    x_sub = x[::step]
    f_sub = spectra[::step, :]
    x_norm = (x_sub - x_sub.min()) / (x_sub.max() - x_sub.min())
    cost = ot.dist(x_norm.reshape(-1, 1), x_norm.reshape(-1, 1), metric="sqeuclidean")

    def to_hist(values: np.ndarray) -> np.ndarray:
        values = np.clip(values, 0, None)
        values = values - values.min()
        total = values.sum()
        return values / total if total > 0 else np.ones(len(values)) / len(values)

    histograms = np.stack([to_hist(f_sub[:, idx]) for idx in range(f_sub.shape[1])], axis=1)
    weights = np.ones(histograms.shape[1]) / histograms.shape[1]
    bary = ot.bregman.barycenter_stabilized(
        histograms,
        cost,
        reg=reg,
        weights=weights,
        numItermax=2000,
        stopThr=1e-9,
    )
    full = np.interp(x, x_sub, bary)
    full = np.clip(full, 0, None)
    norm = np.linalg.norm(full)
    return full / norm if norm > 0 else full
