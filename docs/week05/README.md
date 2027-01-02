# Week 05: Issue-category classifier

## Data
`ml/data/issues_dataset.csv`: 100 synthetic titles written with AI assistance for this project (see `ml/data/SOURCE.md`). No real or personal data.
Checked with pandas: no missing values, no repeated titles, 20 titles per category.

## Label rules
| Label | Use when the report is mainly about |
|---|---|
| auth | login, sessions, passwords, permissions |
| bug | wrong behavior or a crash that fits no other label |
| database | queries, tables, constraints, connections |
| feature | a request for something new |
| ui | layout, appearance, readability |

## Reproduce
```bash
pip install -r requirements.txt
python3 ml/train.py
```
Seed 42, stratified 75/25 split. The vectorizer is inside the pipeline, so it is fitted on training data only. No tuning was done on the test set.
Versions used: Python 3.12, scikit-learn 1.10.0, pandas 3.0.6, joblib 1.6.0.

## Results (25 test titles, 5 per category)
Baseline (most frequent class): accuracy 0.20, macro F1 0.07.
TF-IDF + Logistic Regression: accuracy 0.48, macro F1 0.41.

| Category | Precision | Recall | F1 | Samples |
|---|---|---|---|---|
| auth | 0.33 | 0.20 | 0.25 | 5 |
| bug | 0.40 | 0.40 | 0.40 | 5 |
| database | 0.00 | 0.00 | 0.00 | 5 |
| feature | 0.71 | 1.00 | 0.83 | 5 |
| ui | 0.44 | 0.80 | 0.57 | 5 |

## Error analysis
13 of 25 are wrong (full list in `ml/metrics.json`).
- `database` is never predicted correctly: it is confused with bug, ui and feature. With only 15 training titles per class, many test words were probably never seen in training.
- `feature` works best, likely because requests share similar wording.
- `auth` errors go to bug, ui and database.

## Limitations
Small synthetic data and a single split, so the numbers are unstable. A person must confirm each prediction.
