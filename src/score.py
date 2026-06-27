"""Similarity scoring between resume and job descriptions."""
from __future__ import annotations

import numpy as np


def cosine_similarity(a: list[float], b: list[float]) -> float:
    a_arr, b_arr = np.array(a), np.array(b)
    denom = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
    if denom == 0:
        return 0.0
    return float(np.dot(a_arr, b_arr) / denom)


def rank_by_similarity(resume_vector: list[float], job_vectors: dict[str, list[float]]) -> list[tuple[str, float]]:
    """Returns [(job_id, score), ...] sorted descending by similarity."""
    scored = [(job_id, cosine_similarity(resume_vector, vec)) for job_id, vec in job_vectors.items()]
    return sorted(scored, key=lambda x: x[1], reverse=True)
