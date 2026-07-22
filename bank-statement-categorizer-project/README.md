# AI-Powered Bank Statement Categorizer

A portfolio-ready Python desktop application that converts raw bank exports into categorized, explainable financial intelligence. It demonstrates data cleaning, hybrid text classification, machine-learning model evaluation, desktop GUI engineering, reporting, and financial visual analytics.

![Architecture](assets/architecture.svg)

## Highlights

- Reads CSV, Excel, and table-based PDF bank statements.
- Auto-detects common date, description, debit, credit, amount, and balance headings.
- Cleans descriptions, standardizes dates/currency, removes duplicate transactions, and derives income/expense fields.
- Uses explainable keyword rules first, then a persisted TF-IDF ML model for ambiguous transactions.
- Trains and compares Naive Bayes, Logistic Regression, and Random Forest models in the Settings tab.
- Produces category and monthly spending analysis, KPI cards, largest-category analysis, unusual-transaction checks, duplicate checks, and savings opportunities.
- Supports description/category filtering, manual category correction, model confidence, and methods traceability.
- Exports categorized transactions to Excel; executive financial reports to PDF; Matplotlib charts to PNG; and a Plotly interactive dashboard to HTML.

## Tech Stack

Python 3.12+, pandas, NumPy, scikit-learn, matplotlib, seaborn, Plotly, NLTK, PyQt5, pdfplumber, ReportLab, openpyxl, and joblib.

## Project Structure

```text
bank_statement_categorizer/
├── main.py                 # Application entry point
├── gui.py                  # Responsive dark PyQt5 interface
├── preprocessing.py        # Column detection and data-cleaning service
├── classifier.py           # Rules, TF-IDF models, confidence scores
├── pdf_reader.py           # PDF statement table reader
├── dashboard.py            # KPIs and AI insights
├── visualization.py        # Matplotlib, Seaborn, Plotly visualizations
├── report_generator.py     # PDF and Excel reports
├── utils.py                # Logging and Qt table helpers
├── models/                 # Generated model artifacts (ignored by Git)
├── sample_data/            # Demo bank statement
├── assets/                 # Documentation assets
└── requirements.txt
```

## Install and Run in VS Code

1. Open the extracted `bank_statement_categorizer` directory in VS Code.
2. Create a Python 3.12+ virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies and run the application:

   ```powershell
   pip install -r requirements.txt
   python main.py
   ```

4. Click **Upload Statement** and open `sample_data/sample_bank_statement.csv`.
5. In **Settings**, select **Train / Refresh ML Model** to persist the best model to `models/transaction_classifier.joblib`. Re-import the sample data to let ML classify descriptions unmatched by rules.

## Screenshots

Capture portfolio screenshots after loading the provided data and save them in `screenshots/`. Recommended views: Transaction Table, Dashboard, Category Bar chart, and the model-comparison Settings page.

## Design Notes

The application keeps raw source data out of the GUI layer. `StatementPreprocessor` owns schema normalization, `TransactionClassifier` owns category decisions, `FinancialDashboard` owns calculations and insight text, and export/chart services remain independently testable. Rule-based decisions retain a high explainable confidence; ML predictions disclose their confidence and method.

## Future Enhancements

- Secure local encrypted storage and multi-account profiles.
- OCR support for scanned statement PDFs.
- Background workers for very large files and batch imports.
- Date/amount range controls, recurring-transaction detection, and budget targets.
- Unit tests, CI, signed executable packaging, and user-authored category-rule editor.
