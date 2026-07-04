# Raman Milk Authenticity

Cleaned Raman spectroscopy package for milk consensus spectra, authenticity scoring, and adulteration screening. The repository is organized after the referenced `arjun041008/RamanSpectroscopy` project, but the analysis dump has been split into reusable code, datasets, notebooks, and generated results.

## Repository layout

```text
.
├── data/                 # Packaged Excel datasets and aligned workbooks
│   └── aligned/          # 402-3499 cm-1 aligned spectra used by scoring
├── docs/                 # Dataset and workflow notes
├── notebooks/            # Cleaned notebooks, outputs stripped
├── results/              # Generated figures, CSVs, and workbook outputs
├── scripts/              # Re-runnable workflow entry points
└── src/raman_milk/       # Importable Python package
```

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

For notebook work:

```bash
pip install -e ".[notebooks]"
```

## Core workflows

Build a consensus spectrum from the combined development spectra:

```bash
python scripts/build_consensus.py --input data/combined_raman_spectra.xlsx --output data/raman_consensus_spectra.xlsx
```

Score evaluation spectra against the aligned geometric-median consensus:

```bash
python scripts/score_authenticity.py --output results/authenticity_scores.csv
```

## Included analysis assets

- `data/combined_raman_spectra.xlsx`: combined development Raman spectra.
- `data/raman_consensus_spectra.xlsx`: consensus spectra generated from development spectra.
- `data/raman_preprocessed.xlsx`: spectra produced by the consensus notebook preprocessing pipeline.
- `data/combined_raman_spectra_from_consensus_notebook.xlsx`: source workbook bundled with the consensus notebook archive.
- `data/raman_consensus_spectra_from_consensus_notebook.xlsx`: consensus spectra workbook bundled with the consensus notebook archive.
- `data/raw/`: raw milk Raman text spectra used by the consensus/preprocessing workflow.
- `data/aligned/*.xlsx`: aligned development, consensus, functional intensity, and evaluation workbooks.
- `results/`: retained CSV/figure outputs from alternative windows, L2 metrics, DWT classifier runs, FPCA, permutation tests, and Youden-threshold analyses.

## Notebooks

The notebooks have been cleaned by removing bulky outputs and transient execution metadata. They remain useful as provenance and exploratory analysis records, while reusable logic now lives in `src/raman_milk`.

Recommended reading order:

1. `notebooks/raman_final_dataset_alignment.ipynb`
2. `notebooks/raman_intensity_matrix_functional.ipynb`
3. `notebooks/raman_evaluation_dataset.ipynb`
4. `notebooks/raman_loo_authenticity.ipynb`
5. `notebooks/adulterated_spectra_classification.ipynb`
6. `notebooks/raman_consensus.ipynb`

## Notes

This package keeps generated results because they are part of the analysis record. For a smaller source-only release, archive `results/` separately and keep only `data/`, `src/`, `scripts/`, and `notebooks/`.
