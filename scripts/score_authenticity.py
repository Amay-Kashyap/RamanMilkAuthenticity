from __future__ import annotations

import argparse
from pathlib import Path

from raman_milk import authenticity_scores, load_spectra_table


def main() -> None:
    parser = argparse.ArgumentParser(description="Score Raman spectra against a consensus profile.")
    parser.add_argument("--spectra", default="data/aligned/Eval_Preprocessed_aligned_402_3499_recalibrated.xlsx")
    parser.add_argument("--consensus", default="data/aligned/raman_consensus_spectra_aligned_402_3499.xlsx")
    parser.add_argument("--output", default="results/authenticity_scores.csv")
    parser.add_argument("--consensus-column", default="Geometric Median")
    args = parser.parse_args()

    spectra = load_spectra_table(args.spectra, sheet_name="Aligned Spectra")
    consensus = load_spectra_table(args.consensus, sheet_name="Aligned Spectra")
    scores = authenticity_scores(spectra, consensus, consensus_column=args.consensus_column)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    scores.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()

