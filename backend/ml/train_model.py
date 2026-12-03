"""Train a resume -> job-category classifier (real supervised ML).

No pandas / matplotlib needed (they are blocked by some Windows policies).

Run from the backend/ folder:
    python -m ml.train_model
    python -m ml.train_model --data ml\\data\\UpdatedResumeDataSet.csv

The CSV must have two columns: Category, Resume.
Outputs (ml/artifacts/): resume_classifier.joblib, metrics.json, confusion_matrix.txt
"""
import argparse
import csv
import json
import os
import re
from collections import Counter

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS = os.path.join(HERE, "artifacts")


def clean_text(text: str) -> str:
    text = re.sub(r"http\S+|\S+@\S+", " ", str(text))
    text = re.sub(r"[^A-Za-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def load_csv(path):
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8", errors="ignore") as f:
        for row in csv.DictReader(f):
            cat, res = (row.get("Category") or "").strip(), row.get("Resume") or ""
            if cat and res.strip():
                labels.append(cat)
                texts.append(clean_text(res))
    return texts, labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data", "resume_dataset.csv"))
    args = ap.parse_args()

    texts, labels = load_csv(args.data)
    counts = Counter(labels)
    print(f"Loaded {len(texts)} resumes, {len(counts)} categories")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    print()

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels)

    model = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
        ("clf", LogisticRegression(max_iter=2000, C=5.0)),
    ])

    cv = cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy")
    print(f"5-fold CV accuracy (train set): {cv.mean():.3f} +/- {cv.std():.3f}")

    model.fit(X_train, y_train)          # <-- the actual TRAINING step
    pred = model.predict(X_test)

    acc = accuracy_score(y_test, pred)
    f1 = f1_score(y_test, pred, average="weighted")
    print(f"Test accuracy: {acc:.3f} | weighted F1: {f1:.3f}\n")
    print(classification_report(y_test, pred))

    classes = sorted(counts)
    cm = confusion_matrix(y_test, pred, labels=classes)
    print("Confusion matrix (rows = true, cols = predicted):")
    print(cm)

    os.makedirs(ARTIFACTS, exist_ok=True)
    joblib.dump(model, os.path.join(ARTIFACTS, "resume_classifier.joblib"))
    with open(os.path.join(ARTIFACTS, "confusion_matrix.txt"), "w", encoding="utf-8") as f:
        f.write("Classes (order): " + ", ".join(classes) + "\n")
        f.write(str(cm) + "\n")
    with open(os.path.join(ARTIFACTS, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump({
            "dataset": os.path.basename(args.data), "n_samples": len(texts), "classes": classes,
            "cv_accuracy_mean": round(float(cv.mean()), 4),
            "test_accuracy": round(float(acc), 4), "test_f1_weighted": round(float(f1), 4),
        }, f, indent=2)
    print("\nSaved model + metrics + confusion matrix in", ARTIFACTS)


if __name__ == "__main__":
    main()
