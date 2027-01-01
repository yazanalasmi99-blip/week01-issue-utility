import json
from pathlib import Path
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.pipeline import Pipeline

SEED = 42
DATA_PATH = Path("ml/data/issues_dataset.csv")
OUT_PATH = Path("ml/metrics.json")

df = pd.read_csv(DATA_PATH).dropna(subset=["text", "category", "group_id"])
splitter = StratifiedShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED)
train_idx, test_idx = next(splitter.split(df, df["category"]))

train_df = df.iloc[train_idx]
test_df = df.iloc[test_idx]

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(train_df["text"], train_df["category"])
base_pred = baseline.predict(test_df["text"])

model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
    ("clf", LogisticRegression(max_iter=1000, random_state=SEED)),
])
model.fit(train_df["text"], train_df["category"])
pred = model.predict(test_df["text"])

errors = []
for row, p in zip(test_df.itertuples(), pred):
    if row.category != p:
        errors.append({"id": row.id, "text": row.text, "true": row.category, "pred": p})

report = {
    "seed": SEED,
    "train_rows": len(train_df),
    "test_rows": len(test_df),
    "baseline_accuracy": round(accuracy_score(test_df["category"], base_pred), 4),
    "baseline_macro_f1": round(f1_score(test_df["category"], base_pred, average="macro", zero_division=0), 4),
    "model_accuracy": round(accuracy_score(test_df["category"], pred), 4),
    "model_macro_f1": round(f1_score(test_df["category"], pred, average="macro", zero_division=0), 4),
    "classification_report": classification_report(test_df["category"], pred, output_dict=True, zero_division=0),
    "confusion_matrix": confusion_matrix(test_df["category"], pred).tolist(),
    "errors": errors,
}

import joblib
joblib.dump(model, "ml/model.joblib")
OUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({k: report[k] for k in ["train_rows", "test_rows", "baseline_accuracy", "model_accuracy", "model_macro_f1", "errors"]}, indent=2))
