"""Professional financial chart factory using Matplotlib, Seaborn, and Plotly."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.figure import Figure
import seaborn as sns
import plotly.express as px
import pandas as pd

from dashboard import FinancialDashboard


class FinanceCharts:
    BG, PANEL, TEXT, ACCENT = "#171b26", "#202635", "#e7eaf0", "#4cc9f0"
    @classmethod
    def _figure(cls, title: str) -> tuple[Figure, object]:
        fig = Figure(figsize=(8, 5), facecolor=cls.PANEL, tight_layout=True); ax = fig.add_subplot(111); ax.set_facecolor(cls.PANEL); ax.set_title(title, color=cls.TEXT, weight="bold", pad=14); ax.tick_params(colors=cls.TEXT)
        for spine in ax.spines.values(): spine.set_color("#3b4559")
        return fig, ax
    @classmethod
    def category_bar(cls, frame: pd.DataFrame) -> Figure:
        data = FinancialDashboard.category_spending(frame).head(10); fig, ax = cls._figure("Top Expense Categories")
        sns.barplot(data=data, x="Absolute Amount", y="Category", color=cls.ACCENT, ax=ax); ax.set(xlabel="Amount", ylabel=""); return fig
    @classmethod
    def category_pie(cls, frame: pd.DataFrame) -> Figure:
        data = FinancialDashboard.category_spending(frame); fig, ax = cls._figure("Category-wise Spending")
        ax.pie(data["Absolute Amount"], labels=data.Category, autopct="%1.0f%%", textprops={"color": cls.TEXT}); return fig
    @classmethod
    def monthly_line(cls, frame: pd.DataFrame) -> Figure:
        data = FinancialDashboard.monthly_spending(frame); fig, ax = cls._figure("Monthly Spending Trend")
        ax.plot(data.Month, data["Absolute Amount"], marker="o", color=cls.ACCENT, linewidth=2.5); ax.set(xlabel="Month", ylabel="Expense Amount"); ax.grid(alpha=.2); return fig
    @classmethod
    def income_expense(cls, frame: pd.DataFrame) -> Figure:
        summary = FinancialDashboard.summary(frame); fig, ax = cls._figure("Income vs Expenses")
        ax.bar(["Income", "Expenses"], [summary["Total Income"], summary["Total Expenses"]], color=["#52b788", "#f72585"]); ax.set_ylabel("Amount"); return fig
    @classmethod
    def heatmap(cls, frame: pd.DataFrame) -> Figure:
        expense = frame[frame.Amount < 0].copy(); expense["Weekday"] = expense.Date.dt.day_name(); pivot = expense.pivot_table(index="Weekday", columns="Month", values="Absolute Amount", aggfunc="sum", fill_value=0)
        fig, ax = cls._figure("Spending Heatmap"); sns.heatmap(pivot, cmap="mako", annot=True, fmt=".0f", ax=ax); return fig
    @staticmethod
    def interactive_html(frame: pd.DataFrame, destination: str | Path) -> Path:
        data = FinancialDashboard.category_spending(frame); fig = px.bar(data, x="Category", y="Absolute Amount", color="Category", title="Interactive Category Spending"); fig.update_layout(template="plotly_dark", showlegend=False); path = Path(destination); fig.write_html(path, include_plotlyjs="cdn"); return path
