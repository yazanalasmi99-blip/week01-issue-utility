# Week 05: Issue-Category Classifier

- Dataset: `ml/data/issues_dataset.csv`, 100 synthetic titles, 20 per category (see `ml/data/SOURCE.md`).
- Split: stratified 75/25, seed 42.
- Model: TF-IDF + Logistic Regression, compared with a dummy baseline.
- Result: accuracy 0.48 vs. 0.20, macro F1 0.41 vs. 0.07.
- Weak spot: `database` titles are all misclassified on the test set. The dataset is too small.
- Run: `python3 ml/train.py`
