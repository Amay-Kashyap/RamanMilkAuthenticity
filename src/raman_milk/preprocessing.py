from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from scipy.signal import savgol_filter
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve


def _shift_column(df: pd.DataFrame) -> str:
    for candidate in ("Raman Shift", "Raman shift", "Shift", "Wavenumber", "Unnamed: 0"):
        if candidate in df.columns:
            return candidate
    return df.columns[0]


def as_wide_spectra(df: pd.DataFrame) -> pd.DataFrame:
    """Return a wide spectra table with the first column named `Raman Shift`."""
    df = df.copy()
    first = _shift_column(df)
    if first != "Raman Shift":
        df = df.rename(columns={first: "Raman Shift"})
    df["Raman Shift"] = pd.to_numeric(df["Raman Shift"], errors="coerce")
    return df.dropna(subset=["Raman Shift"]).sort_values("Raman Shift")


def normalize_columns(df: pd.DataFrame, shift_column: str = "Raman Shift") -> pd.DataFrame:
    """Min-max normalize each spectrum column independently."""
    out = df.copy()
    for column in out.columns:
        if column == shift_column:
            continue
        values = pd.to_numeric(out[column], errors="coerce").to_numpy(dtype=float)
        span = np.nanmax(values) - np.nanmin(values)
        out[column] = 0.0 if span == 0 else (values - np.nanmin(values)) / span
    return out


def sg_smooth(y: np.ndarray, window: int = 5, polyorder: int = 2) -> np.ndarray:
    """Apply Savitzky-Golay smoothing to one spectrum."""
    return savgol_filter(np.asarray(y, dtype=float), window_length=window, polyorder=polyorder)


def als_baseline(y: np.ndarray, lam: float = 1e5, p: float = 0.01, n_iter: int = 10) -> np.ndarray:
    """Asymmetric least-squares baseline estimate."""
    y = np.asarray(y, dtype=float)
    length = len(y)
    diff = diags([1, -2, 1], [0, 1, 2], shape=(length - 2, length), format="csc")
    penalty = lam * diff.T.dot(diff)
    weights = np.ones(length)
    for _ in range(n_iter):
        weight_matrix = diags(weights, 0, format="csc")
        baseline = spsolve(weight_matrix + penalty, weights * y)
        weights = np.where(y > baseline, p, 1 - p)
    return baseline


def l2_normalize(y: np.ndarray) -> np.ndarray:
    """Scale one spectrum to unit L2 norm."""
    y = np.asarray(y, dtype=float)
    norm = np.linalg.norm(y)
    return y / norm if norm > 0 else y


def preprocess_spectrum(
    y: np.ndarray,
    smooth_window: int = 5,
    polyorder: int = 2,
    baseline_lam: float = 1e5,
    baseline_p: float = 0.01,
    baseline_iter: int = 10,
) -> np.ndarray:
    """Smooth, baseline-correct, clip, and L2-normalize one spectrum."""
    y = sg_smooth(y, window=smooth_window, polyorder=polyorder)
    y = y - als_baseline(y, lam=baseline_lam, p=baseline_p, n_iter=baseline_iter)
    y = np.clip(y, 0, None)
    return l2_normalize(y)


def preprocess_table(df: pd.DataFrame, shift_column: str = "Raman Shift") -> pd.DataFrame:
    """Apply the notebook preprocessing pipeline to every spectrum column."""
    wide = as_wide_spectra(df)
    out = pd.DataFrame({shift_column: wide["Raman Shift"].to_numpy()})
    for column in wide.columns:
        if column == "Raman Shift":
            continue
        out[column] = preprocess_spectrum(pd.to_numeric(wide[column], errors="coerce").to_numpy(dtype=float))
    return out


def align_spectra(
    df: pd.DataFrame,
    start: int = 402,
    stop: int = 3499,
    step: int = 1,
    shift_column: str = "Raman Shift",
) -> pd.DataFrame:
    """Interpolate spectra onto a shared integer Raman-shift grid."""
    wide = as_wide_spectra(df)
    grid = np.arange(start, stop + step, step)
    aligned = pd.DataFrame({shift_column: grid})
    source_x = wide["Raman Shift"].to_numpy(dtype=float)

    for column in wide.columns:
        if column == "Raman Shift":
            continue
        y = pd.to_numeric(wide[column], errors="coerce").to_numpy(dtype=float)
        mask = np.isfinite(source_x) & np.isfinite(y)
        if mask.sum() < 2:
            aligned[column] = np.nan
            continue
        interpolator = interp1d(
            source_x[mask],
            y[mask],
            kind="linear",
            bounds_error=False,
            fill_value="extrapolate",
        )
        aligned[column] = interpolator(grid)
    return aligned
