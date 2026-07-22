"""Dark, responsive PyQt5 desktop interface."""
from __future__ import annotations
import logging
from pathlib import Path
import pandas as pd
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QAction, QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel, QMainWindow, QMessageBox, QPushButton, QProgressBar, QTableView, QTabWidget, QTextEdit, QVBoxLayout, QWidget)
from classifier import CATEGORIES, TransactionClassifier
from dashboard import FinancialDashboard
from pdf_reader import PDFStatementReader
from preprocessing import StatementPreprocessor
from report_generator import ReportGenerator
from utils import frame_model
from visualization import FinanceCharts

DARK = """QWidget,QMainWindow{background:#171b26;color:#e7eaf0;font-family:Segoe UI;font-size:10pt}QTabWidget::pane{border:1px solid #30394a;background:#202635}QTabBar::tab{background:#202635;color:#b8c1d0;padding:10px 18px}QTabBar::tab:selected{color:#4cc9f0;background:#29334a;border-top:2px solid #4cc9f0}QPushButton{background:#286b91;color:white;border:0;border-radius:5px;padding:8px 12px;font-weight:bold}QPushButton:hover{background:#3183ae}QComboBox,QTextEdit{background:#252d3d;border:1px solid #3b4559;border-radius:4px;padding:5px}QTableView{background:#202635;alternate-background-color:#252d3d;gridline-color:#3b4559}QHeaderView::section{background:#29334a;padding:6px;border:0}QProgressBar{border:1px solid #3b4559;border-radius:4px;text-align:center}QProgressBar::chunk{background:#4cc9f0}QLabel#Title{font-size:20pt;font-weight:bold}QLabel#KPI{font-size:15pt;font-weight:bold;color:#4cc9f0}"""

class BankCategorizerWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__(); self.data: pd.DataFrame | None = None; self.chart = None; self.classifier = TransactionClassifier(); self.setWindowTitle("AI-Powered Bank Statement Categorizer"); self.resize(1380, 820); self._ui(); self.statusBar().showMessage("Ready — upload a bank statement.")
    def _ui(self) -> None:
        root = QWidget(); self.setCentralWidget(root); layout = QVBoxLayout(root); header = QHBoxLayout(); title=QLabel("AI-Powered Bank Statement Categorizer"); title.setObjectName("Title"); header.addWidget(title); header.addStretch(); upload=QPushButton("Upload Statement"); upload.clicked.connect(self.import_file); header.addWidget(upload); layout.addLayout(header)
        self.tabs=QTabWidget(); self.tabs.addTab(self._home(),"Home"); self.tabs.addTab(self._transactions(),"Transactions"); self.tabs.addTab(self._dashboard(),"Dashboard"); self.tabs.addTab(self._charts(),"Charts"); self.tabs.addTab(self._reports(),"Reports"); self.tabs.addTab(self._settings(),"Settings"); layout.addWidget(self.tabs); self.progress=QProgressBar(); layout.addWidget(self.progress)
    def _home(self):
        tab=QWidget(); box=QVBoxLayout(tab); text=QLabel("Import CSV, Excel, or table-based PDF bank statements.\n\nThe application standardizes your data, applies explainable category rules, then asks a trained ML model for ambiguous descriptions."); text.setWordWrap(True); box.addWidget(text); button=QPushButton("Choose Bank Statement"); button.clicked.connect(self.import_file); box.addWidget(button); box.addStretch(); return tab
    def _transactions(self):
        tab=QWidget(); box=QVBoxLayout(tab); controls=QHBoxLayout(); self.search=QTextEdit(); self.search.setPlaceholderText("Search description…"); self.search.setFixedHeight(34); self.search.textChanged.connect(self.filter_table); self.category=QComboBox(); self.category.addItems(["All Categories"]+CATEGORIES); self.category.currentTextChanged.connect(self.filter_table); edit=QPushButton("Apply Category to Selected Row"); edit.clicked.connect(self.edit_category); controls.addWidget(self.search,1); controls.addWidget(self.category); controls.addWidget(edit); box.addLayout(controls); self.transaction_view=QTableView(); self.transaction_view.setAlternatingRowColors(True); self.transaction_view.setSortingEnabled(True); box.addWidget(self.transaction_view); return tab
    def _dashboard(self):
        tab=QWidget(); box=QVBoxLayout(tab); self.kpis=QHBoxLayout(); self.kpi_labels={};
        for key in ("Total Income","Total Expenses","Net Balance","Transactions"):
            label=QLabel(f"{key}\n—"); label.setObjectName("KPI"); self.kpis.addWidget(label); self.kpi_labels[key]=label
        box.addLayout(self.kpis); self.insights=QTextEdit(); self.insights.setReadOnly(True); box.addWidget(QLabel("AI Financial Insights")); box.addWidget(self.insights); return tab
    def _charts(self):
        tab=QWidget(); box=QVBoxLayout(tab); row=QHBoxLayout(); self.chart_choice=QComboBox(); self.chart_choice.addItems(["Category Bar", "Category Pie", "Monthly Trend", "Income vs Expense", "Spending Heatmap"]); button=QPushButton("Generate Chart"); button.clicked.connect(self.draw_chart); interactive=QPushButton("Export Plotly HTML"); interactive.clicked.connect(self.plotly_export); row.addWidget(self.chart_choice); row.addWidget(button); row.addWidget(interactive); row.addStretch(); box.addLayout(row); self.chart_box=QVBoxLayout(); box.addLayout(self.chart_box); return tab
    def _reports(self):
        tab=QWidget(); box=QVBoxLayout(tab)
        for label, callback in (("Export Categorized Excel",self.excel_export),("Export PDF Financial Report",self.pdf_export),("Save Current Chart PNG",self.png_export)):
            b=QPushButton(label); b.clicked.connect(callback); box.addWidget(b)
        box.addStretch(); return tab
    def _settings(self):
        tab=QWidget(); box=QVBoxLayout(tab); train=QPushButton("Train / Refresh ML Model"); train.clicked.connect(self.train_model); box.addWidget(QLabel("Model settings and category training")); box.addWidget(train); self.model_results=QTextEdit(); self.model_results.setReadOnly(True); box.addWidget(self.model_results); box.addStretch(); return tab
    def _run(self,label,func):
        self.progress.setValue(20); self.statusBar().showMessage(label); QApplication.processEvents()
        try: func(); self.progress.setValue(100); self.statusBar().showMessage(label+" complete.",5000)
        except Exception as exc: logging.exception(label); self.progress.setValue(0); QMessageBox.critical(self,"Operation failed",str(exc))
    def import_file(self):
        path,_=QFileDialog.getOpenFileName(self,"Upload bank statement","","Statements (*.csv *.xlsx *.pdf)")
        if not path:return
        def load():
            suffix=Path(path).suffix.lower(); raw= pd.read_csv(path) if suffix==".csv" else (pd.read_excel(path) if suffix==".xlsx" else PDFStatementReader.read(path)); cleaned=StatementPreprocessor.clean(raw); self.data=self.classifier.categorize(cleaned.frame); self.refresh(); self.statusBar().showMessage(f"Loaded {len(self.data)} transactions; removed {cleaned.duplicates_removed} duplicate(s).",8000)
        self._run("Importing and categorizing statement",load)
    def refresh(self):
        if self.data is None:return
        self.filter_table(); summary=FinancialDashboard.summary(self.data)
        for key,value in summary.items(): self.kpi_labels[key].setText(f"{key}\n{value:,.2f}" if isinstance(value,float) else f"{key}\n{value}")
        self.insights.setText("\n\n".join("• "+item for item in FinancialDashboard.insights(self.data)))
    def filter_table(self):
        if self.data is None:return
        filtered=self.data[self.data.Description.str.contains(self.search.toPlainText(),case=False,na=False)] if self.search.toPlainText() else self.data
        if self.category.currentText()!="All Categories": filtered=filtered[filtered.Category==self.category.currentText()]
        self.transaction_view.setModel(frame_model(filtered))
    def edit_category(self):
        if self.data is None or not self.transaction_view.selectionModel().hasSelection():
            QMessageBox.warning(self,"Selection required","Select a visible transaction row, then choose a category."); return
        visible=self.transaction_view.model(); selected=self.transaction_view.selectionModel().selectedRows()[0].row(); description=visible.index(selected, list(self.data.columns).index("Description")).data(); index=self.data.index[self.data.Description==description][0]; TransactionClassifier.set_category(self.data,index,self.category.currentText() if self.category.currentText()!="All Categories" else "Others"); self.refresh()
    def draw_chart(self):
        if self.data is None:return QMessageBox.warning(self,"Data required","Import a statement first.")
        creators={"Category Bar":FinanceCharts.category_bar,"Category Pie":FinanceCharts.category_pie,"Monthly Trend":FinanceCharts.monthly_line,"Income vs Expense":FinanceCharts.income_expense,"Spending Heatmap":FinanceCharts.heatmap}
        def draw():
            self.chart=creators[self.chart_choice.currentText()](self.data)
            while self.chart_box.count(): item=self.chart_box.takeAt(0); item.widget() and item.widget().deleteLater()
            self.chart_box.addWidget(FigureCanvas(self.chart))
        self._run("Generating chart",draw)
    def train_model(self): self._run("Training ML models",lambda: self.model_results.setText(self.classifier.train().to_string(index=False)))
    def _need(self):
        if self.data is None: QMessageBox.warning(self,"Data required","Import a statement first."); return False
        return True
    def excel_export(self):
        if not self._need():return
        path,_=QFileDialog.getSaveFileName(self,"Export Excel","categorized_statement.xlsx","Excel (*.xlsx)"); path and self._run("Exporting Excel",lambda:ReportGenerator.excel(path,self.data,FinancialDashboard.summary(self.data),FinancialDashboard.category_spending(self.data)))
    def pdf_export(self):
        if not self._need():return
        path,_=QFileDialog.getSaveFileName(self,"Export PDF","financial_report.pdf","PDF (*.pdf)"); path and self._run("Exporting PDF",lambda:ReportGenerator.pdf(path,FinancialDashboard.summary(self.data),FinancialDashboard.insights(self.data),FinancialDashboard.category_spending(self.data),self.chart))
    def png_export(self):
        if not self.chart:return QMessageBox.information(self,"No chart","Generate a chart first.")
        path,_=QFileDialog.getSaveFileName(self,"Save PNG","spending_chart.png","PNG (*.png)"); path and self._run("Saving PNG",lambda:self.chart.savefig(path,dpi=220,bbox_inches="tight",facecolor=self.chart.get_facecolor()))
    def plotly_export(self):
        if not self._need():return
        path,_=QFileDialog.getSaveFileName(self,"Export Interactive Dashboard","spending_dashboard.html","HTML (*.html)"); path and self._run("Exporting Plotly dashboard",lambda:FinanceCharts.interactive_html(self.data,path))
