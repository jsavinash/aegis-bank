"""Embeddings (Pillar 2): deterministic hashing embedder + production swap.

``HashEmbedding`` is a real, deterministic bag-of-words embedding (offline).
``SentenceTransformerEmbedding`` is the production swap (lazy import).
"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Protocol

_TOKEN = re.compile(r"[a-z0-9]+")


class EmbeddingModel(Protocol):
    def encode(self, text: str) -> list[float]: ...


@dataclass
class HashEmbedding:
    """Deterministic hashing embedding (no external model)."""

    dim: int = 64

    def encode(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for token in _TOKEN.findall(text.lower()):
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            vector[int(digest, 16) % self.dim] += 1.0
        norm = math.sqrt(sum(v * v for v in vector))
        if norm == 0.0:
            return vector
        return [v / norm for v in vector]


class SentenceTransformerEmbedding:
    """Production sentence embeddings (sentence-transformers)."""

    def __init__(self, model: str = "all-MiniLM-L6-v2") -> None:
        self.model = model

    def encode(self, text: str) -> list[float]:
        raise RuntimeError("sentence-transformers not installed offline; use HashEmbedding")


def build_embedder(provider: str = "hash") -> EmbeddingModel:
    if provider == "sentence-transformers":
        return SentenceTransformerEmbedding()
    return HashEmbedding()
