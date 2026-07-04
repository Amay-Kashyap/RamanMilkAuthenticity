from __future__ import annotations

import numpy as np
import pandas as pd
import pywt
from sklearn.metrics import roc_curve

from .preprocessing import as_wide_spectra


def dwt_band_distance(a: np.ndarray, b: np.ndarray, wavelet: str = "db4", levels: tuple[int, ...] = (5, 6)) -> float:
    """L2 distance between selected DWT detail bands."""
    coeff_a = pywt.wavedec(a, wavelet)
    coeff_b = pywt.wavedec(b, wavelet)
    pieces = []
    for level in levels:
        idx = -level
        if abs(idx) <= min(len(coeff_a), len(coeff_b)):
            n = min(len(coeff_a[idx]), len(coeff_b[idx]))
            pieces.append(coeff_a[idx][:n] - coeff_b[idx][:n])
    if not pieces:
        return float("nan")
    return float(np.linalg.norm(np.concatenate(pieces)))


def authenticity_scores(
    spectra: pd.DataFrame,
    consensus: pd.DataFrame,
    consensus_column: str = "Geometric Median",
    shift_column: str = "Raman Shift",
) -> pd.DataFrame:
    """Score spectra by distance from a selected consensus spectrum."""
    spectra = as_wide_spectra(spectra)
    consensus = as_wide_spectra(consensus)
    reference = pd.to_numeric(consensus[consensus_column], errors="coerce").to_numpy(dtype=float)
    rows = []
    for column in spectra.columns:
        if column == shift_column:
            continue
        values = pd.to_numeric(spectra[column], errors="coerce").to_numpy(dtype=float)
        mask = np.isfinite(values) & np.isfinite(reference)
        l2 = float(np.linalg.norm(values[mask] - reference[mask]))
        dwt = dwt_band_distance(values[mask], reference[mask])
        rows.append({"sample": column, "l2_distance": l2, "dwt_d5d6_distance": dwt})
    scores = pd.DataFrame(rows)
    for metric in ("l2_distance", "dwt_d5d6_distance"):
        mean = scores[metric].mean()
        std = scores[metric].std(ddof=0)
        scores[f"z_{metric}"] = 0.0 if std == 0 else (scores[metric] - mean) / std
    scores["authenticity_score"] = -scores[["z_l2_distance", "z_dwt_d5d6_distance"]].mean(axis=1)
    return scores


def youden_threshold(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Return the ROC threshold maximizing Youden's J statistic."""
    fpr, tpr, thresholds = roc_curve(y_true, scores)
    return float(thresholds[np.argmax(tpr - fpr)])
