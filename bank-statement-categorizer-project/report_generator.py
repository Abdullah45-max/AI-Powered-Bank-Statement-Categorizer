"""Export categorized statements to polished PDF and Excel reports."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import pandas as pd
from matplotlib.figure import Figure
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class ReportGenerator:
    @staticmethod
    def excel(path: str | Path, frame: pd.DataFrame, summary: dict[str, float], category: pd.DataFrame) -> Path:
        path = Path(path)
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            frame.to_excel(writer, sheet_name="Categorized Transactions", index=False); pd.DataFrame(summary.items(), columns=["Metric", "Value"]).to_excel(writer, sheet_name="Summary", index=False); category.to_excel(writer, sheet_name="Category Spending", index=False)
            for sheet in writer.sheets.values():
                sheet.freeze_panes = "A2"
                for col in sheet.columns: sheet.column_dimensions[col[0].column_letter].width = min(max(len(str(cell.value or "")) for cell in col) + 2, 32)
        return path
    @staticmethod
    def pdf(path: str | Path, summary: dict[str, float], insights: list[str], category: pd.DataFrame, chart: Figure | None) -> Path:
        path = Path(path); styles = getSampleStyleSheet(); story = [Paragraph("AI-Powered Bank Statement Categorizer", styles["Title"]), Paragraph(f"Financial Summary Report · {datetime.now():%d %b %Y}", styles["Normal"]), Spacer(1, 12)]
        metric = [["Metric", "Value"]] + [[key, f"{value:,.2f}" if isinstance(value, float) else str(value)] for key, value in summary.items()]; table = Table(metric, hAlign="LEFT"); table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#263248")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.25,colors.grey)])); story += [table, Spacer(1, 12), Paragraph("AI Insights", styles["Heading2"])]
        story += [Paragraph(f"• {item}", styles["BodyText"]) for item in insights]; story += [Spacer(1, 10), Paragraph("Top Expense Categories", styles["Heading2"])]
        rows = [["Category", "Amount"]] + [[str(name), f"{amount:,.2f}"] for name, amount in category.head(10).itertuples(index=False, name=None)]; ct = Table(rows, hAlign="LEFT"); ct.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#263248")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.25,colors.grey)])); story += [ct]
        image = None
        if chart:
            image = path.with_suffix(".chart.png"); chart.savefig(image, dpi=150, bbox_inches="tight", facecolor=chart.get_facecolor()); story += [Spacer(1, 14), Image(str(image), width=6.6*inch, height=4.1*inch)]
        SimpleDocTemplate(str(path), pagesize=A4).build(story)
        if image and image.exists(): image.unlink()
        return path
