"""Loads the trained resume classifier and predicts the best-fit job category."""
import os
import re
import joblib

_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "ml", "artifacts", "resume_classifier.joblib",
)
_model = None


def _clean(text: str) -> str:
    text = re.sub(r"http\S+|\S+@\S+", " ", str(text))
    text = re.sub(r"[^A-Za-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def _load():
    global _model
    if _model is None and os.path.exists(_MODEL_PATH):
        _model = joblib.load(_MODEL_PATH)
    return _model


def predict_category(resume_text: str, top_k: int = 3):
    """Return {'label', 'confidence', 'top'} or None if the model is not trained yet."""
    model = _load()
    if model is None or not resume_text or not resume_text.strip():
        return None
    proba = model.predict_proba([_clean(resume_text)])[0]
    ranked = sorted(zip(model.classes_, proba), key=lambda x: x[1], reverse=True)[:top_k]
    top = [{"label": str(l), "confidence": round(float(p) * 100, 1)} for l, p in ranked]
    return {"label": top[0]["label"], "confidence": top[0]["confidence"], "top": top}
