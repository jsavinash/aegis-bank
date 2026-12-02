from aegis.agents.retrieval import GraphStore, HybridRetriever, Router, cosine
from aegis.agents.state import EvidenceItem


def _items() -> list[EvidenceItem]:
    return [
        EvidenceItem(source="p", kind="typology", ref="a", snippet="structuring cash deposits"),
        EvidenceItem(source="p", kind="typology", ref="b", snippet="mule network fan-in"),
        EvidenceItem(
            source="p",
            kind="kyc",
            ref="c",
            snippet="old record",
            superseded_on="2025-01-01",
        ),
    ]


def test_hybrid_search_skips_superseded() -> None:
    r = HybridRetriever(_items())
    refs = [i.ref for i in r.search("mule network", k=3)]
    assert "b" in refs
    assert "c" not in refs


def test_graph_respects_temporal_edges() -> None:
    g = GraphStore()
    g.add_edge("cust", "ben", None)
    g.add_edge("cust", "old", "2025-01-01")
    assert g.neighbourhood("cust", hops=1, as_of="2026-12-02") == ["ben"]
    assert "old" in g.neighbourhood("cust", hops=1, as_of="2024-01-01")


def test_router_routes_network_questions() -> None:
    r = Router()
    assert r.should_use_graph("find mule ring connected to beneficiary")
    assert not r.should_use_graph("what is the record retention period")


def test_cosine() -> None:
    assert cosine([1.0, 0.0], [1.0, 0.0]) == 1.0
    assert cosine([1.0, 0.0], [0.0, 1.0]) == 0.0
