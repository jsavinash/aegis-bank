"""Cross-encoder reranking (Pillar 3): overlap reranker + production swap."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

_TOKEN = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> set[str]:
    return set(_TOKEN.findall(text.lower()))


class Reranker(Protocol):
    def rerank(self, query: str, docs: list[tuple[str, str]]) -> list[tuple[str, str]]: ...


@dataclass
class OverlapReranker:
    """Offline reranker: rank by query-term overlap."""

    def rerank(self, query: str, docs: list[tuple[str, str]]) -> list[tuple[str, str]]:
        q = _tokens(query)
        if not q:
            return docs
        scored = [(len(q & _tokens(text)) / len(q), ref, text) for ref, text in docs]
        scored.sort(key=lambda t: -t[0])
        return [(ref, text) for _, ref, text in scored]


class SentenceCrossEncoderReranker:
    """Production cross-encoder (sentence-transformers CrossEncoder)."""

    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2") -> None:
        self.model = model

    def rerank(self, query: str, docs: list[tuple[str, str]]) -> list[tuple[str, str]]:
        raise RuntimeError("cross-encoder not installed offline; use OverlapReranker")


def build_reranker(provider: str = "overlap") -> Reranker:
    if provider == "cross-encoder":
        return SentenceCrossEncoderReranker()
    return OverlapReranker()
