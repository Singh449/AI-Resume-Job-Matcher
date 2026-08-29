from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.preprocess import clean_text


def _fit_vectorizer(texts: List[str]) -> TfidfVectorizer:
    """Fit a fresh vocabulary for every resume/job comparison."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    vectorizer.fit(texts)
    return vectorizer


def _terms_from_vector(vectorizer: TfidfVectorizer, vector) -> List[str]:
    features = vectorizer.get_feature_names_out()
    return [features[i] for i in vector.nonzero()[1]] if vector.nnz else []


def analyze_match(resume_text: str, job_text: str) -> Dict[str, object]:
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_text)
    try:
        vectorizer = _fit_vectorizer([cleaned_resume, cleaned_job])
    except ValueError as exc:
        raise ValueError("Use meaningful words rather than only punctuation or common stop words.") from exc
    resume_vec, job_vec = vectorizer.transform([cleaned_resume, cleaned_job])
    score = cosine_similarity(resume_vec, job_vec)[0][0]
    resume_terms = set(_terms_from_vector(vectorizer, resume_vec))
    job_terms = set(_terms_from_vector(vectorizer, job_vec))

    return {
        "match_percent": int(np.round(score * 100)),
        "matched_keywords": sorted(resume_terms & job_terms),
        "missing_keywords": sorted(job_terms - resume_terms),
        "resume_word_count": len(cleaned_resume.split()),
        "job_word_count": len(cleaned_job.split()),
    }
