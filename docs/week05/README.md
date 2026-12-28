# Week 05 — Applied Machine Learning (Issue-Category Classifier)

- Dataset: `ml/data/issues_dataset.csv` (fictional/sanitized issue texts with `group_id` for leak-free splitting; seed `42`).
- Pipeline: `ml/train.py` (`GroupShuffleSplit`, `DummyClassifier` baseline vs. `TfidfVectorizer` + `LogisticRegression`, saving metrics/errors to `ml/metrics.json`).
- Error Analysis: Small sample size causes bias toward frequent UI/interface terms (e.g., `table`, `checkbox`, `keyboard shortcut` misclassified as `ui`).
- Run: `python3 ml/train.py`
