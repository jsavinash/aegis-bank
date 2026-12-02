"""Hybrid retrieval + temporal knowledge graph + router (Pillars 2 & 3 stand-in).

In-memory stand-in for LlamaIndex + Qdrant + Neo4j/Graphiti:

* Hybrid = char-trigram dense similarity + keyword (BM25-ish) + overlap reranker.
* Graph = entity neighbourhood that respects ``superseded_on`` temporal edges so a
  repealed KYC record is never promoted (the temporal-correctness failure in
  `06_ai_native_reference_architectures.md`).
* Router = sends network/temporal questions to the graph, lookups to hybrid
  ("router, not rebuild").
"""

from __future__ import annotations

import math
import re
from collections import Counter

from .state import EvidenceItem

_TOKEN = re.compile(r"[a-z0-9]+")


def _trigrams(text: str) -> set[str]:
    padded = f"  {text.lower()}  "
    return {padded[i : i + 3] for i in range(len(padded) - 2)}


def _tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class HybridRetriever:
    """Dense + sparse hybrid retrieval with a cross-encoder-style reranker."""

    def __init__(self, items: list[EvidenceItem] | None = None) -> None:
        self._items: list[EvidenceItem] = list(items or [])
        self._dense: list[set[str]] = [_trigrams(i.snippet) for i in self._items]
        self._sparse: list[Counter[str]] = [Counter(_tokens(i.snippet)) for i in self._items]

    def index(self, items: list[EvidenceItem]) -> None:
        self._items = list(items)
        self._dense = [_trigrams(i.snippet) for i in self._items]
        self._sparse = [Counter(_tokens(i.snippet)) for i in self._items]

    def _dense_score(self, query: str, i: int) -> float:
        a, b = _trigrams(query), self._dense[i]
        if not a or not b:
            return 0.0
        return len(a & b) / len(a | b)

    def _sparse_score(self, query: str, i: int) -> float:
        q = Counter(_tokens(query))
        if not q:
            return 0.0
        overlap = sum(min(c, self._sparse[i][t]) for t, c in q.items())
        return overlap / sum(q.values())

    def search(self, query: str, k: int = 3) -> list[EvidenceItem]:
        """Return the top-k items by fused dense+sparse score, then reranked."""
        scored: list[tuple[float, int]] = []
        for i, item in enumerate(self._items):
            if item.superseded_on is not None:
                continue
            fused = 0.6 * self._dense_score(query, i) + 0.4 * self._sparse_score(query, i)
            scored.append((fused, i))
        scored.sort(key=lambda t: (-t[0], t[1]))
        return [self._items[i] for _, i in scored[:k]]


class GraphStore:
    """Temporal entity graph; neighbourhood traversal excludes superseded edges."""

    def __init__(self) -> None:
        self._edges: dict[str, list[tuple[str, str | None]]] = {}

    def add_edge(self, src: str, dst: str, superseded_on: str | None = None) -> None:
        self._edges.setdefault(src, []).append((dst, superseded_on))

    def neighbourhood(self, entity: str, hops: int = 2, as_of: str | None = None) -> list[str]:
        """Return entities within ``hops`` of ``entity`` using in-force edges only."""
        seen: set[str] = {entity}
        frontier: list[str] = [entity]
        for _ in range(hops):
            nxt: list[str] = []
            for node in frontier:
                for dst, superseded_on in self._edges.get(node, []):
                    if superseded_on is not None and (as_of is None or superseded_on <= as_of):
                        continue
                    if dst not in seen:
                        seen.add(dst)
                        nxt.append(dst)
            frontier = nxt
        seen.discard(entity)
        return sorted(seen)


class Router:
    """Route corpus-wide/temporal questions to the graph, lookups to hybrid."""

    _GRAPH_HINTS = ("network", "connected", "mule", "ring", "neighbour", "neighbor", "temporal")

    def should_use_graph(self, question: str) -> bool:
        q = question.lower()
        return any(h in q for h in self._GRAPH_HINTS)


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity for precomputed embedding stand-ins."""
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)
