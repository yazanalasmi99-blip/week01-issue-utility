"""Compare duplicate thresholds on labeled pairs: PYTHONPATH=. python3 ml/threshold_eval.py"""
import csv

from backend.ai import similarity

rows = list(csv.DictReader(open("ml/data/duplicate_pairs.csv")))
scores = [(similarity(r["title_a"], [r["title_b"]])[0], int(r["duplicate"])) for r in rows]
print("threshold precision recall f1")
for t in [0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6]:
    tp = sum(s >= t and y for s, y in scores)
    fp = sum(s >= t and not y for s, y in scores)
    fn = sum(s < t and y for s, y in scores)
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    print(f"{t:<9} {p:<9.2f} {r:<6.2f} {2 * p * r / (p + r) if p + r else 0:.2f}")
