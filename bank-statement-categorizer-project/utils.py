"""Application logging, data-table and application-settings helpers."""
from __future__ import annotations
import logging
from pathlib import Path
import pandas as pd
from PyQt5.QtGui import QStandardItem, QStandardItemModel

def configure_logging() -> None:
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(filename="logs/application.log", level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

def frame_model(frame: pd.DataFrame, limit: int = 1500) -> QStandardItemModel:
    shown = frame.head(limit); model = QStandardItemModel(len(shown), len(shown.columns)); model.setHorizontalHeaderLabels([str(c) for c in shown.columns])
    for i, (_, row) in enumerate(shown.iterrows()):
        for j, value in enumerate(row):
            item = QStandardItem("" if pd.isna(value) else str(value)); item.setEditable(False); model.setItem(i, j, item)
    return model
