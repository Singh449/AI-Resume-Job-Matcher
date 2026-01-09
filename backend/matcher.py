import os
import pickle
from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from preprocess import clean_text

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "tfidf.pkl")


def _load_vectorizer() -> TfidfVectorizer | None:
    if not os.path.exists(MODEL_PATH):
        return None
    try:
        with open(MODEL_PATH, "rb") as f:
            return pickle.load(f)
    except Exception:
        # If the placeholder is empty or corrupt, just retrain on demand.
        return None


def _save_vectorizer(vectorizer: TfidfVectorizer) -> None:
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(vectorizer, f)


def _fit_vectorizer(texts: List[str]) -> TfidfVectorizer:
    # Small, explainable model: bag-of-words TF-IDF with English stopwords.
    vectorizer = TfidfVectorizer(stop_words="english")
    vectorizer.fit(texts)
    return vectorizer


def _terms_from_vector(vectorizer: TfidfVectorizer, vector) -> List[str]:
    features = vectorizer.get_feature_names_out()
    if vector.nnz == 0:
        return []
    indices = vector.nonzero()[1]
    return [features[i] for i in indices]


def analyze_match(resume_text: str, job_text: str) -> Dict[str, object]:
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_text)

    vectorizer = _load_vectorizer()
    if vectorizer is None:
        vectorizer = _fit_vectorizer([cleaned_resume, cleaned_job])
        _save_vectorizer(vectorizer)

    tfidf_matrix = vectorizer.transform([cleaned_resume, cleaned_job])
    resume_vec = tfidf_matrix[0]
    job_vec = tfidf_matrix[1]

    score = cosine_similarity(resume_vec, job_vec)[0][0]
    match_percent = int(np.round(score * 100))

    resume_terms = set(_terms_from_vector(vectorizer, resume_vec))
    job_terms = set(_terms_from_vector(vectorizer, job_vec))

    matched = sorted(resume_terms & job_terms)
    missing = sorted(job_terms - resume_terms)

    return {
        "match_percent": match_percent,
        "matched_keywords": matched,
        "missing_keywords": missing,
    }