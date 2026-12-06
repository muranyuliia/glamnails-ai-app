"""Навчання AI-компонента: TF-IDF (символьні n-грами) + Multinomial Naive Bayes.

v1 — базова модель з ЛР2: тільки текстовий опис, 5 класів.
v2 — розширена модель з ЛР6 (варіант А): 8 класів + додаткові ознаки
     (довжина нігтів, привід) у вигляді службових токенів у тексті.

Запуск:  python ml/train_model.py
Результат: ml/artifacts/style_clf_v1.joblib, ml/artifacts/style_clf_v2.joblib
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
ARTIFACTS = BASE / "artifacts"
RANDOM_STATE = 42


def compose_v2_text(text: str, length: str, occasion: str) -> str:
    """Додаткові ознаки подаються як службові токени (ЛР6, варіант А)."""
    return f"{text} __len_{length} __occ_{occasion}"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_pipeline() -> Pipeline:
    return Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    sublinear_tf=True,
                    min_df=1,
                ),
            ),
            ("clf", MultinomialNB(alpha=0.2)),
        ]
    )


def train(version: str) -> dict:
    rows = load(DATA / f"dataset_{version}.csv")
    if version == "v1":
        x = [r["text"] for r in rows]
    else:
        x = [compose_v2_text(r["text"], r["length"], r["occasion"]) for r in rows]
    y = [r["style"] for r in rows]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    pipe = build_pipeline()
    pipe.fit(x_train, y_train)
    acc = accuracy_score(y_test, pipe.predict(x_test))

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, ARTIFACTS / f"style_clf_{version}.joblib")

    meta = {
        "version": version,
        "algorithm": "TF-IDF(char_wb 3-5) + MultinomialNB(alpha=0.2)",
        "library": "scikit-learn",
        "classes": sorted(set(y)),
        "train_size": len(x_train),
        "test_size": len(x_test),
        "holdout_accuracy": round(float(acc), 4),
        "random_state": RANDOM_STATE,
    }
    print(f"\n=== {version} === accuracy={acc:.4f}")
    print(classification_report(y_test, pipe.predict(x_test), zero_division=0))
    return meta


def main() -> None:
    meta = {v: train(v) for v in ("v1", "v2")}
    (ARTIFACTS / "model_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Збережено:", ARTIFACTS)


if __name__ == "__main__":
    main()
