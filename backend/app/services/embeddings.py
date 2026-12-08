from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from ..config import settings


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model)


def embed(text: str) -> list[float]:
    # all-MiniLM truncates at 256 word-pieces; fine for a first version
    vec = _model().encode(text, normalize_embeddings=True)
    return vec.astype(float).tolist()


def embed_many(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.zeros((0, settings.embedding_dim))
    return _model().encode(texts, normalize_embeddings=True, batch_size=32)
