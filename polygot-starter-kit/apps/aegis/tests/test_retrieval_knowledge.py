from aegis.agents.retrieval import cosine
from aegis.agents.state import EvidenceItem
from aegis.ai.backends import InMemoryVectorStore
from aegis.ai.embeddings import HashEmbedding, build_embedder
from aegis.ai.rerank import OverlapReranker, build_reranker
from aegis.ai.temporal_kg import TemporalGraph


def test_hash_embedding_deterministic_and_similar() -> None:
    model = HashEmbedding(dim=64)
    a = model.encode("mule network funds")
    b = model.encode("mule network funds")
    assert a == b
    assert cosine(a, model.encode("mule ring")) > cosine(a, model.encode("kyc documents"))


def test_build_embedder_default() -> None:
    assert build_embedder() is not None


def test_overlap_reranker_orders_by_overlap() -> None:
    docs = [("a", "unrelated text"), ("b", "mule network ring")]
    ranked = OverlapReranker().rerank("mule network", docs)
    assert ranked[0][0] == "b"
    assert build_reranker() is not None


def test_temporal_graph_respects_validity() -> None:
    g = TemporalGraph()
    g.add("cust", "ben", "2020-01-01")
    g.add("cust", "old", "2010-01-01")
    g.supersede("cust", "old", "2025-01-01")
    assert g.neighbors("cust", "2024-01-01") == ["ben", "old"]
    assert g.neighbors("cust", "2026-01-01") == ["ben"]


def test_vector_store_with_embeddings_and_reranker() -> None:
    store = InMemoryVectorStore(embedder=HashEmbedding(), reranker=OverlapReranker())
    store.upsert(EvidenceItem(source="s", kind="k", ref="r1", snippet="kyc documents verified"))
    store.upsert(EvidenceItem(source="s", kind="k", ref="r2", snippet="mule network fan-in"))
    results = store.search("mule network", k=2)
    assert results[0].ref == "r2"
