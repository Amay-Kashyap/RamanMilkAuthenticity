from __future__ import annotations

import argparse
from pathlib import Path

from raman_milk import align_spectra, consensus_table, load_spectra_table, normalize_columns


def main() -> None:
    parser = argparse.ArgumentParser(description="Build aligned Raman consensus spectra.")
    parser.add_argument("--input", default="data/combined_raman_spectra.xlsx")
    parser.add_argument("--output", default="data/raman_consensus_spectra.xlsx")
    parser.add_argument("--start", type=int, default=402)
    parser.add_argument("--stop", type=int, default=3499)
    args = parser.parse_args()

    spectra = load_spectra_table(args.input)
    aligned = align_spectra(spectra, start=args.start, stop=args.stop)
    normalized = normalize_columns(aligned)
    consensus = consensus_table(normalized)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    consensus.to_excel(args.output, index=False)


if __name__ == "__main__":
    main()

