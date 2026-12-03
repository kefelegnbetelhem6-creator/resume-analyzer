"""Embedding‑based job recommender (offline TF‑IDF + TruncatedSVD).

This module builds a TF‑IDF matrix on the resume plus all job descriptions and
reduces it to a dense vector space with ``TruncatedSVD``.  The resulting dense
embeddings can be compared with cosine similarity to rank jobs for a given
resume.  No external model download is required – everything runs with the
existing ``scikit‑learn`` dependency.
"""

from typing import List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity

# Number of latent dimensions for the dense embedding. Adjust as needed.
_EMBEDDING_DIM = 100


def _fit_vectorizer_and_svd(corpus: List[str]):
    """Fit a TF‑IDF vectorizer and TruncatedSVD on *corpus*.

    Returns a tuple ``(vectorizer, svd)`` that can be reused to embed any text
    drawn from the same domain.
    """
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)
    svd = TruncatedSVD(n_components=_EMBEDDING_DIM, random_state=42)
    svd.fit(tfidf_matrix)
    return vectorizer, svd


def embed_text(text: str, vectorizer: TfidfVectorizer, svd: TruncatedSVD) -> np.ndarray:
    """Return a dense embedding for *text* using a pre‑fitted ``vectorizer``/``svd``.

    Raises ``ValueError`` if ``text`` is empty.
    """
    if not text or not text.strip():
        raise ValueError("Text to embed must be a non‑empty string.")
    tfidf_vec = vectorizer.transform([text])
    dense_vec = svd.transform(tfidf_vec)
    return dense_vec[0]


def rank_jobs_embedding(resume_text: str, job_texts: List[str]) -> List[Tuple[int, float]]:
    """Rank *job_texts* against *resume_text*.

    The function builds a shared TF‑IDF + SVD model on the union of the resume
    and all job descriptions, then computes cosine similarity between the resume
    vector and each job vector.  It returns a list ``[(job_index, similarity), …]``
    sorted descending by similarity.
    """
    # Fit on the combined corpus so that the embedding space is consistent.
    corpus = [resume_text] + job_texts
    vectorizer, svd = _fit_vectorizer_and_svd(corpus)
    resume_vec = embed_text(resume_text, vectorizer, svd).reshape(1, -1)
    job_vecs = np.vstack([embed_text(t, vectorizer, svd) for t in job_texts])
    sims = cosine_similarity(resume_vec, job_vecs).flatten()
    ranked = sorted(enumerate(sims.tolist()), key=lambda x: x[1], reverse=True)
    return ranked
