# Workflow Summary

1. Align spectra onto the shared 402-3499 cm-1 Raman-shift grid.
2. Preprocess spectra with Savitzky-Golay smoothing, ALS baseline correction, clipping, and L2 normalization.
3. Normalize spectra column-wise when running downstream aligned-matrix scoring.
4. Build consensus spectra from authentic/control samples.
5. Compute per-sample distances to consensus profiles.
6. Combine L2 and DWT D5:D6 distances into authenticity scores.
7. Select Youden thresholds on development labels.
8. Apply fixed thresholds to evaluation and adulterated spectra.

The package exposes these steps through `raman_milk.preprocessing`, `raman_milk.consensus`, and `raman_milk.authenticity`.
