from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_PATH = Path(__file__).resolve().parent.parent / "ml" / "model.joblib"
THRESHOLD = 0.2  # best F1 on ml/data/duplicate_pairs.csv

try:
    model = joblib.load(MODEL_PATH)  # our own file; never load untrusted pickles
except Exception:
    model = None  # the application still works without a model


def predict(title: str):
    if model is None:
        return None, None
    probs = model.predict_proba([title])[0]
    best = probs.argmax()
    return str(model.classes_[best]), round(float(probs[best]), 3)


def similarity(title: str, others: list[str]) -> list[float]:
    if not others:
        return []
    try:
        vectors = TfidfVectorizer(ngram_range=(1, 2)).fit_transform([title, *others])
    except ValueError:  # no usable words
        return [0.0] * len(others)
    return cosine_similarity(vectors[0:1], vectors[1:])[0].tolist()


def duplicates(issue, open_issues, limit: int = 3):
    others = [o for o in open_issues if o.id != issue.id]
    scores = similarity(issue.title, [o.title for o in others])
    ranked = sorted(zip(scores, others), key=lambda pair: -pair[0])
    return [(o, round(s, 2)) for s, o in ranked if s >= THRESHOLD][:limit]
