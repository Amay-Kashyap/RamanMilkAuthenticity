# Dataset Notes

## Development spectra

- `data/combined_raman_spectra.xlsx`
- `data/combined_raman_spectra_from_consensus_notebook.xlsx`
- `data/aligned/raman_valid_samples_combined_aligned_402_3499.xlsx`
- `data/raw/*.txt`

These contain the authentic/control milk spectra used to build consensus profiles and development-set thresholds. The `data/raw` text files are the raw milk spectra from the consensus/preprocessing notebook archive.

## Consensus spectra

- `data/raman_consensus_spectra.xlsx`
- `data/raman_consensus_spectra_from_consensus_notebook.xlsx`
- `data/aligned/raman_consensus_spectra_aligned_402_3499.xlsx`

Consensus profiles include arithmetic mean, robust median centre, geometric median, and other notebook-derived consensus columns where available.

## Preprocessed spectra

- `data/raman_preprocessed.xlsx`

This workbook is the cleaned output of the consensus notebook preprocessing pipeline: Savitzky-Golay smoothing, ALS baseline correction, clipping, and L2 normalization.

## Functional/adulterated spectra

- `data/raman_functional_intensity_matrix_bspline_n4.xlsx`
- `data/aligned/raman_functional_intensity_matrix_bspline_n4_aligned_402_3499.xlsx`

These matrices support the adulteration and functional-region analyses.

## Evaluation spectra

- `data/aligned/Eval_Preprocessed_aligned_402_3499.xlsx`
- `data/aligned/Eval_Preprocessed_aligned_402_3499_recalibrated.xlsx`

These are the aligned evaluation spectra used for authenticity and adulteration scoring.

## Derived result workbooks

- `data/raman_loo_authenticity_scores.xlsx`
- `data/raman_loo_eval_results.xlsx`
- `data/adulterated_classification_results.xlsx`

These summarize the leave-one-out authenticity workflow and development/evaluation adulteration classifier results.
