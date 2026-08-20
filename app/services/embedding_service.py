"""
Embedding & Semantic Matching Service (Phase 6/7).

Design: if an OPENAI_API_KEY is configured, this can be swapped to call a
real embedding API. To keep the project runnable out-of-the-box for a demo
(no API key, no network dependency, no cost), the default implementation
uses TF-IDF + cosine similarity as a transparent, deterministic semantic
similarity proxy — the same "rule-based fallback" pattern used elsewhere in
this project when no GenAI key is available.

The public function `semantic_similarity()` is the seam: swap its internals
later to call a real embedding model without touching any calling code.
"""

from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def semantic_similarity(text_a: str, text_b: str) -> float:
    """
    Returns a similarity score from 0-100 between two texts.

    Uses TF-IDF cosine similarity by default (no API key needed). This
    captures shared vocabulary/context reasonably well for resume-vs-JD
    matching, though a real embedding model (Phase upgrade) would better
    capture true semantic equivalence between differently-worded phrases.
    """
    text_a = (text_a or "").strip()
    text_b = (text_b or "").strip()
    if not text_a or not text_b:
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        tfidf_matrix = vectorizer.fit_transform([text_a, text_b])
    except ValueError:
        # Happens if both texts are only stopwords/empty after cleaning
        return 0.0

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(float(similarity) * 100, 2)
