"""PDF table extraction for common bank-statement layouts."""
from __future__ import annotations

from pathlib import Path
import pandas as pd
import pdfplumber


class PDFStatementReader:
    @staticmethod
    def read(path: str | Path) -> pd.DataFrame:
        rows: list[list[str]] = []
        header: list[str] | None = None
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables() or []:
                    clean = [[(cell or "").strip() for cell in row] for row in table if any(cell for cell in row)]
                    if not clean: continue
                    if header is None:
                        header, clean = clean[0], clean[1:]
                    rows.extend(clean)
        if not header or not rows: raise ValueError("No transaction table could be extracted from this PDF.")
        width = len(header); rows = [row[:width] + [""] * max(0, width - len(row)) for row in rows]
        return pd.DataFrame(rows, columns=header)
