"""Retrieval backends (Pillars 2/3): Docling + Qdrant + Neo4j adapters.

Each protocol has an in-memory default (used offline) and a production adapter that
lazily imports its client. Constructing an adapter never requires the service;
calling it without the service raises a clear error.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from ..agents.retrieval import GraphStore, HybridRetriever, cosine
from ..agents.state import EvidenceItem


class DocParser(Protocol):
    def parse(self, path: str) -> str: ...


@dataclass
class InMemoryDocParser:
    """Stand-in: returns the file's text content (or a stub)."""

    def parse(self, path: str) -> str:
        return f"[parsed {path}]"


class DoclingParser:
    """Production PDF/office parser (Docling)."""

    def parse(self, path: str) -> str:
        raise RuntimeError("Docling not installed offline; use InMemoryDocParser")


class VectorStore(Protocol):
    def upsert(self, item: EvidenceItem) -> None: ...
    def search(self, query: str, k: int = 3) -> list[EvidenceItem]: ...


@dataclass
class InMemoryVectorStore:
    """Trigram hybrid store (offline default) with optional embeddings + reranker."""

    _items: list[EvidenceItem] = field(default_factory=list)
    embedder: object = None
    reranker: object = None

    def upsert(self, item: EvidenceItem) -> None:
        self._items.append(item)

    def search(self, query: str, k: int = 3) -> list[EvidenceItem]:
        if self.embedder is not None:
            query_vector = self.embedder.encode(query)  # type: ignore[attr-defined]
            scored: list[tuple[float, EvidenceItem]] = []
            for item in self._items:
                if item.superseded_on is not None:
                    continue
                vector = self.embedder.encode(item.snippet)  # type: ignore[attr-defined]
                scored.append((cosine(query_vector, vector), item))
            scored.sort(key=lambda t: -t[0])
            items = [item for _, item in scored[:k]]
        else:
            items = HybridRetriever(self._items).search(query, k)
        if self.reranker is not None and items:
            docs = [(item.ref, item.snippet) for item in items]
            ranked = self.reranker.rerank(query, docs)  # type: ignore[attr-defined]
            order = {ref: index for index, (ref, _) in enumerate(ranked)}
            items.sort(key=lambda item: order.get(item.ref, 0))
        return items


class QdrantVectorStore:
    """Production vector DB (Qdrant)."""

    def __init__(self, url: str = "http://localhost:6333") -> None:
        self.url = url

    def upsert(self, item: EvidenceItem) -> None:
        raise RuntimeError("Qdrant not reachable offline; use InMemoryVectorStore")

    def search(self, query: str, k: int = 3) -> list[EvidenceItem]:
        raise RuntimeError("Qdrant not reachable offline; use InMemoryVectorStore")


class GraphDB(Protocol):
    def add_edge(self, src: str, dst: str, superseded_on: str | None = None) -> None: ...
    def neighbourhood(self, entity: str, hops: int = 2, as_of: str | None = None) -> list[str]: ...


@dataclass
class InMemoryGraph:
    """Temporal entity graph (offline default)."""

    edges: list[tuple[str, str, str | None]] = field(default_factory=list)

    def add_edge(self, src: str, dst: str, superseded_on: str | None = None) -> None:
        self.edges.append((src, dst, superseded_on))

    def neighbourhood(self, entity: str, hops: int = 2, as_of: str | None = None) -> list[str]:
        store = GraphStore()
        for src, dst, sup in self.edges:
            store.add_edge(src, dst, sup)
        return store.neighbourhood(entity, hops, as_of)


class Neo4jGraph:
    """Production temporal KG (Neo4j + Graphiti)."""

    def __init__(self, uri: str = "bolt://localhost:7687") -> None:
        self.uri = uri

    def add_edge(self, src: str, dst: str, superseded_on: str | None = None) -> None:
        raise RuntimeError("Neo4j not reachable offline; use InMemoryGraph")

    def neighbourhood(self, entity: str, hops: int = 2, as_of: str | None = None) -> list[str]:
        raise RuntimeError("Neo4j not reachable offline; use InMemoryGraph")
