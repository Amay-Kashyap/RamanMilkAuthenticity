"""Utilities for Raman milk authenticity and adulteration analysis."""

from .io import load_spectra_table, save_excel_with_readme
from .preprocessing import align_spectra, as_wide_spectra, normalize_columns, preprocess_spectrum, preprocess_table
from .consensus import (
    arithmetic_mean,
    bspline_mean,
    geometric_median,
    robust_median_centre,
    consensus_table,
    wasserstein_barycenter,
)
from .authenticity import authenticity_scores, youden_threshold

__all__ = [
    "align_spectra",
    "arithmetic_mean",
    "as_wide_spectra",
    "authenticity_scores",
    "bspline_mean",
    "consensus_table",
    "geometric_median",
    "load_spectra_table",
    "normalize_columns",
    "preprocess_spectrum",
    "preprocess_table",
    "robust_median_centre",
    "save_excel_with_readme",
    "wasserstein_barycenter",
    "youden_threshold",
]
