"""Local embedding model wrapper — no API cost, works offline once downloaded."""
from __future__ import annotations

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.config import config


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    return SentenceTransformer(config.embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]
