"""Hybrid keyword and machine-learning transaction categorization."""
from __future__ import annotations

from pathlib import Path
import re

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


CATEGORIES = ["Food & Dining", "Grocery", "Fuel", "Transport", "Shopping", "Medical", "Utilities", "Education", "Entertainment", "Salary", "Investment", "Transfer", "ATM Withdrawal", "Online Shopping", "Bills", "Rent", "Insurance", "Taxes", "Travel", "Others"]


class TransactionClassifier:
    RULES = {
        "Food & Dining": ("RESTAURANT", "CAFE", "PIZZA", "BURGER", "FOODPANDA", "UBER EATS"), "Grocery": ("GROCERY", "SUPERMARKET", "MART", "WHOLESALE"), "Fuel": ("FUEL", "PETROL", "SHELL", "PSO"), "Transport": ("UBER", "CAREEM", "TAXI", "METRO"), "Shopping": ("CLOTHING", "MALL", "STORE"), "Medical": ("HOSPITAL", "PHARMACY", "CLINIC", "DOCTOR"), "Utilities": ("ELECTRIC", "GAS", "WATER", "INTERNET"), "Education": ("SCHOOL", "UNIVERSITY", "COURSE", "TUITION"), "Entertainment": ("NETFLIX", "CINEMA", "SPOTIFY", "STEAM"), "Salary": ("SALARY", "PAYROLL", "WAGES"), "Investment": ("INVESTMENT", "MUTUAL FUND", "BROKER"), "Transfer": ("TRANSFER", "IBFT", "EASYPAISA", "JAZZCASH"), "ATM Withdrawal": ("ATM", "CASH WITHDRAWAL"), "Online Shopping": ("AMAZON", "DARAZ", "ONLINE", "PAYPAL"), "Bills": ("BILL PAYMENT", "MOBILE BILL"), "Rent": ("RENT", "LANDLORD"), "Insurance": ("INSURANCE", "TAKAFUL"), "Taxes": ("TAX", "FBR", "REVENUE"), "Travel": ("AIRLINES", "HOTEL", "BOOKING.COM", "FLIGHT"),
    }

    def __init__(self, model_path: str | Path = "models/transaction_classifier.joblib") -> None:
        self.model_path = Path(model_path); self.model: Pipeline | None = None
        if self.model_path.exists(): self.model = joblib.load(self.model_path)

    def rule_category(self, description: str) -> str:
        value = str(description).upper()
        for category, keywords in self.RULES.items():
            if any(keyword in value for keyword in keywords): return category
        return "Others"

    def categorize(self, frame: pd.DataFrame) -> pd.DataFrame:
        output = frame.copy(); rules = output["Description"].map(self.rule_category)
        output["Category"] = rules; output["Method"] = np.where(rules.eq("Others"), "Rule-based fallback", "Rule-based")
        output["Confidence"] = np.where(rules.eq("Others"), 0.45, 0.95)
        if self.model:
            unknown = rules.eq("Others")
            if unknown.any():
                probabilities = self.model.predict_proba(output.loc[unknown, "Description"]); predicted = self.model.classes_[probabilities.argmax(axis=1)]
                output.loc[unknown, "Category"] = predicted; output.loc[unknown, "Confidence"] = probabilities.max(axis=1); output.loc[unknown, "Method"] = "Machine Learning"
        return output

    @staticmethod
    def _seed_training_data() -> pd.DataFrame:
        examples = [(word, category) for category, words in TransactionClassifier.RULES.items() for word in words]
        expanded = ([(f"{word} PAYMENT", category) for word, category in examples] +
                    [(f"{word} ONLINE TRANSACTION", category) for word, category in examples] + examples)
        return pd.DataFrame(expanded, columns=["Description", "Category"])

    def train(self, labeled: pd.DataFrame | None = None) -> pd.DataFrame:
        train_data = self._seed_training_data() if labeled is None else pd.concat([self._seed_training_data(), labeled[["Description", "Category"]]])
        x_train, x_test, y_train, y_test = train_test_split(train_data.Description, train_data.Category, test_size=.25, random_state=42, stratify=train_data.Category)
        candidates = {"Naive Bayes": MultinomialNB(), "Logistic Regression": LogisticRegression(max_iter=1500, class_weight="balanced"), "Random Forest": RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced")}
        scores, best_score, best_pipeline = [], -1., None
        for name, estimator in candidates.items():
            pipeline = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)), ("model", estimator)])
            pipeline.fit(x_train, y_train); accuracy = pipeline.score(x_test, y_test); scores.append((name, accuracy))
            if accuracy > best_score: best_score, best_pipeline = accuracy, pipeline
        self.model = best_pipeline; self.model_path.parent.mkdir(parents=True, exist_ok=True); joblib.dump(self.model, self.model_path)
        return pd.DataFrame(scores, columns=["Model", "Validation Accuracy"]).sort_values("Validation Accuracy", ascending=False)

    @staticmethod
    def set_category(frame: pd.DataFrame, row: int, category: str) -> None:
        if category not in CATEGORIES: raise ValueError("Unknown category.")
        frame.loc[row, ["Category", "Method", "Confidence"]] = [category, "User edited", 1.0]
