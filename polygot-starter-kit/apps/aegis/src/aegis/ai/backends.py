"""Retrieval backends (Pillars 2/3): Docling + Qdrant + Neo4j adapters.

Each protocol has an in-memory default (used offline) and a production adapter that
lazily imports its client. Constructing an adapter never requires the service;
calling it without the service raises a clear error.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol

from ..agents.retrieval import GraphStore, HybridRetriever, cosine
from ..agents.state import EvidenceItem
from .embeddings import HashEmbedding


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
        try:
            from docling.document_converter import DocumentConverter  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError("Docling not installed offline; use InMemoryDocParser") from exc
        converter = DocumentConverter()
        result = converter.convert(path)
        return str(result.document.export_to_markdown())


class VectorStore(Protocol):
    def upsert(self, item: EvidenceItem) -> None: ...
    def search(self, query: str, k: int = 3, tenant: str | None = None) -> list[EvidenceItem]: ...


@dataclass
class InMemoryVectorStore:
    """Trigram hybrid store (offline default) with optional embeddings + reranker."""

    _items: list[EvidenceItem] = field(default_factory=list)
    embedder: object = None
    reranker: object = None

    def upsert(self, item: EvidenceItem) -> None:
        self._items.append(item)

    def search(self, query: str, k: int = 3, tenant: str | None = None) -> list[EvidenceItem]:
        scoped = [
            item
            for item in self._items
            if (tenant is None or item.tenant == tenant) and item.superseded_on is None
        ]
        if self.embedder is not None:
            query_vector = self.embedder.encode(query)  # type: ignore[attr-defined]
            scored: list[tuple[float, EvidenceItem]] = []
            for item in scoped:
                vector = self.embedder.encode(item.snippet)  # type: ignore[attr-defined]
                scored.append((cosine(query_vector, vector), item))
            scored.sort(key=lambda t: -t[0])
            items = [item for _, item in scored[:k]]
        else:
            items = HybridRetriever(scoped).search(query, k)
        if self.reranker is not None and items:
            docs = [(item.ref, item.snippet) for item in items]
            ranked = self.reranker.rerank(query, docs)  # type: ignore[attr-defined]
            order = {ref: index for index, (ref, _) in enumerate(ranked)}
            items.sort(key=lambda item: order.get(item.ref, 0))
        return items


class QdrantVectorStore:
    """Production vector DB (Qdrant REST). ``embedder`` vectorizes text."""

    def __init__(
        self,
        base_url: str = "http://localhost:6333",
        collection: str = "aegis",
        embedder: object | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.collection = collection
        self.embedder = embedder or HashEmbedding()

    def _request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=10.0) as response:  # noqa: S310
                decoded: dict[str, object] = json.loads(response.read().decode("utf-8"))
                return decoded
        except (urllib.error.URLError, TimeoutError) as exc:
            raise RuntimeError(f"Qdrant not reachable at {self.base_url}: {exc}") from exc

    def upsert(self, item: EvidenceItem) -> None:
        vector = self.embedder.encode(item.snippet)  # type: ignore[attr-defined]
        point = {
            "id": abs(hash(item.ref)) % (2**63),
            "vector": vector,
            "payload": {
                "ref": item.ref,
                "source": item.source,
                "kind": item.kind,
                "snippet": item.snippet,
                "tenant": item.tenant,
            },
        }
        self._request(
            "PUT", f"/collections/{self.collection}/points?wait=true", {"points": [point]}
        )

    def search(self, query: str, k: int = 3, tenant: str | None = None) -> list[EvidenceItem]:
        vector = self.embedder.encode(query)  # type: ignore[attr-defined]
        body: dict[str, object] = {"vector": vector, "limit": k}
        if tenant is not None:
            body["filter"] = {"must": [{"key": "tenant", "match": {"value": tenant}}]}
        decoded = self._request("POST", f"/collections/{self.collection}/points/search", body)
        results = decoded.get("result", [])
        items: list[EvidenceItem] = []
        if isinstance(results, list):
            for entry in results:
                if not isinstance(entry, dict):
                    continue
                payload = entry.get("payload", {})
                if isinstance(payload, dict):
                    items.append(
                        EvidenceItem(
                            source=str(payload.get("source", "")),
                            kind=str(payload.get("kind", "")),
                            ref=str(payload.get("ref", "")),
                            snippet=str(payload.get("snippet", "")),
                        )
                    )
        return items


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
    """Production temporal KG (Neo4j HTTP API)."""

    def __init__(self, base_url: str = "http://localhost:7474") -> None:
        self.base_url = base_url.rstrip("/")

    def _commit(self, statement: str, parameters: dict[str, object]) -> dict[str, object]:
        data = json.dumps(
            {"statements": [{"statement": statement, "parameters": parameters}]}
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/db/neo4j/tx/commit",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=10.0) as response:  # noqa: S310
                decoded: dict[str, object] = json.loads(response.read().decode("utf-8"))
                return decoded
        except (urllib.error.URLError, TimeoutError) as exc:
            raise RuntimeError(f"Neo4j not reachable at {self.base_url}: {exc}") from exc

    def add_edge(self, src: str, dst: str, superseded_on: str | None = None) -> None:
        self._commit(
            "MERGE (a:Entity {id:$src}) MERGE (b:Entity {id:$dst}) "
            "MERGE (a)-[r:LINK]->(b) SET r.valid_to = $sup",
            {"src": src, "dst": dst, "sup": superseded_on},
        )

    def neighbourhood(self, entity: str, hops: int = 2, as_of: str | None = None) -> list[str]:
        decoded = self._commit(
            "MATCH (a:Entity {id:$id})-[r:LINK]->(b) "
            "WHERE r.valid_to IS NULL OR r.valid_to > $as_of RETURN b.id AS id",
            {"id": entity, "as_of": as_of or "9999-12-31"},
        )
        results = decoded.get("results", [])
        out: list[str] = []
        if isinstance(results, list) and results and isinstance(results[0], dict):
            data = results[0].get("data", [])
            if isinstance(data, list):
                for row in data:
                    if isinstance(row, dict) and isinstance(row.get("row"), list) and row["row"]:
                        out.append(str(row["row"][0]))
        return sorted(out)
