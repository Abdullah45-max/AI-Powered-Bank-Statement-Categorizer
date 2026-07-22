"""Bank-statement normalization and resilient column detection."""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class CleaningResult:
    frame: pd.DataFrame
    duplicates_removed: int
    missing_amounts_removed: int


class StatementPreprocessor:
    """Converts heterogeneous bank exports into a consistent transaction schema."""

    FIELD_ALIASES = {
        "date": ("date", "transaction date", "posting date", "value date", "txn date"),
        "description": ("description", "narration", "particulars", "merchant", "details", "transaction details"),
        "amount": ("amount", "transaction amount", "value", "debit/credit"),
        "debit": ("debit", "withdrawal", "money out", "dr"),
        "credit": ("credit", "deposit", "money in", "cr"),
        "balance": ("balance", "running balance", "available balance"),
    }

    @classmethod
    def _find_column(cls, columns: list[str], field: str) -> str | None:
        normal = {str(c).strip().lower(): c for c in columns}
        for alias in cls.FIELD_ALIASES[field]:
            if alias in normal:
                return normal[alias]
        for normalized, original in normal.items():
            if any(alias in normalized for alias in cls.FIELD_ALIASES[field]):
                return original
        return None

    @staticmethod
    def _currency_number(value: object) -> float:
        if pd.isna(value): return np.nan
        text = str(value).strip().replace(",", "")
        negative = text.startswith("(") and text.endswith(")")
        text = re.sub(r"[^0-9.\-]", "", text)
        try: amount = float(text)
        except ValueError: return np.nan
        return -abs(amount) if negative else amount

    @classmethod
    def clean(cls, raw: pd.DataFrame) -> CleaningResult:
        if raw.empty: raise ValueError("The uploaded statement has no data rows.")
        data = raw.copy(); data.columns = [str(c).strip() for c in data.columns]
        date_col, desc_col = cls._find_column(list(data.columns), "date"), cls._find_column(list(data.columns), "description")
        if not date_col or not desc_col: raise ValueError("Could not detect both a date and description column. Rename them and try again.")
        amount_col, debit_col, credit_col = (cls._find_column(list(data.columns), key) for key in ("amount", "debit", "credit"))
        if not amount_col and not debit_col and not credit_col: raise ValueError("Could not detect an amount, debit, or credit column.")
        result = pd.DataFrame({"Date": pd.to_datetime(data[date_col], errors="coerce", dayfirst=False), "Description": data[desc_col].fillna("").astype(str)})
        result["Description"] = result["Description"].str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
        if amount_col:
            result["Amount"] = data[amount_col].map(cls._currency_number)
        else:
            debit = data[debit_col].map(cls._currency_number) if debit_col else 0
            credit = data[credit_col].map(cls._currency_number) if credit_col else 0
            result["Amount"] = pd.Series(credit).fillna(0) - pd.Series(debit).fillna(0)
        balance_col = cls._find_column(list(data.columns), "balance")
        if balance_col: result["Balance"] = data[balance_col].map(cls._currency_number)
        result = result.dropna(subset=["Date"])
        missing_amounts = int(result["Amount"].isna().sum()); result = result.dropna(subset=["Amount"])
        before = len(result); result = result.drop_duplicates(subset=["Date", "Description", "Amount"])
        result["Transaction Type"] = np.where(result["Amount"] >= 0, "Income", "Expense")
        result["Absolute Amount"] = result["Amount"].abs(); result["Month"] = result["Date"].dt.to_period("M").astype(str)
        result = result.sort_values("Date").reset_index(drop=True)
        return CleaningResult(result, before - len(result), missing_amounts)
