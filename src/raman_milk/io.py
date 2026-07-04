from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_spectra_table(path: str | Path, sheet_name: str | int = 0) -> pd.DataFrame:
    """Load a Raman spectra workbook or delimited text file."""
    path = Path(path)
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet_name)
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in {".tsv", ".txt"}:
        return pd.read_csv(path, sep=None, engine="python")
    raise ValueError(f"Unsupported spectra file type: {path.suffix}")


def save_excel_with_readme(
    data: pd.DataFrame,
    path: str | Path,
    readme: str,
    sheet_name: str = "Aligned Spectra",
) -> None:
    """Write a data sheet plus a README sheet, matching the packaged datasets."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name=sheet_name)
        pd.DataFrame({"README": [readme]}).to_excel(writer, index=False, sheet_name="README")

