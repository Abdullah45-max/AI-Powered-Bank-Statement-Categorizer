"""Financial KPIs and explainable AI-style spending insights."""
from __future__ import annotations

import pandas as pd


class FinancialDashboard:
    @staticmethod
    def summary(frame: pd.DataFrame) -> dict[str, float]:
        income = float(frame.loc[frame["Amount"] > 0, "Amount"].sum())
        expenses = float(-frame.loc[frame["Amount"] < 0, "Amount"].sum())
        return {"Total Income": income, "Total Expenses": expenses, "Net Balance": income - expenses, "Transactions": len(frame)}

    @staticmethod
    def category_spending(frame: pd.DataFrame) -> pd.DataFrame:
        expense = frame[frame.Amount < 0]
        return expense.groupby("Category", as_index=False)["Absolute Amount"].sum().sort_values("Absolute Amount", ascending=False)

    @staticmethod
    def monthly_spending(frame: pd.DataFrame) -> pd.DataFrame:
        expense = frame[frame.Amount < 0]
        return expense.groupby("Month", as_index=False)["Absolute Amount"].sum()

    @classmethod
    def insights(cls, frame: pd.DataFrame) -> list[str]:
        expense = frame[frame.Amount < 0]
        if expense.empty: return ["No expense transactions are available for spending insights."]
        categories = cls.category_spending(frame); top = categories.iloc[0]
        monthly = cls.monthly_spending(frame); average = monthly["Absolute Amount"].mean()
        q1, q3 = expense["Absolute Amount"].quantile([.25, .75]); threshold = q3 + 1.5 * (q3 - q1)
        unusual = expense[expense["Absolute Amount"] > threshold]
        duplicate_count = int(frame.duplicated(subset=["Date", "Description", "Amount"]).sum())
        saving = float(top["Absolute Amount"] * .10)
        return [
            f"Highest spending category: {top['Category']} ({top['Absolute Amount']:,.2f}).",
            f"Average monthly expense: {average:,.2f} across {len(monthly)} month(s).",
            f"Unusual transactions: {len(unusual)} expense(s) exceed the IQR threshold of {threshold:,.2f}.",
            f"Potential duplicate transactions detected: {duplicate_count}.",
            f"Saving opportunity: reducing {top['Category']} by 10% could save about {saving:,.2f}.",
        ]
