from typing import Any

import pytest
from aegis.agents.state import EvidenceItem
from aegis.ai.backends import (
    DoclingParser,
    InMemoryGraph,
    InMemoryVectorStore,
    Neo4jGraph,
    QdrantVectorStore,
)
from aegis.ai.inference import MockLLM, OllamaLLM, build_llm
from aegis.ai.integrations import (
    EnvSecretStore,
    FineractClient,
    MockAuthorizer,
    MockCoreBanking,
    MockIdentity,
    OpenSanctionsProvider,
)
from aegis.ai.lexicon import Control, LexiconKG, Obligation
from aegis.ai.lexicon import handle as lexicon_handle
from aegis.ai.observability import InMemoryTracer, build_tracer
from aegis.ai.sentinel import hot_score, warm_path
from aegis.ai.training import LogisticModel, TrainExample, train_fraud_model
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_mock_llm_schema_valid() -> None:
    llm = MockLLM()
    assert llm.complete("hi", schema="s") == '{"ok": true, "schema": "s"}'
    assert build_llm().complete("x").startswith("mock:")


def test_remote_llm_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        OllamaLLM().complete("x")


def test_training_fits_and_predicts() -> None:
    examples = [
        TrainExample(features={"x": 1.0}, label=1.0),
        TrainExample(features={"x": 0.0}, label=0.0),
    ]
    model, metrics = train_fraud_model(examples)
    assert metrics["accuracy"] == 1.0
    assert model.predict({"x": 1.0}) > model.predict({"x": 0.0})
    assert 0.0 <= model.score({"x": 1.0}) <= 1.0


def test_registry() -> None:
    from aegis.ai.training import ModelRegistry

    reg = ModelRegistry()
    reg.register("m", LogisticModel(), {"accuracy": 1.0})
    assert reg.get("m") is not None
    assert reg.metrics("m")["accuracy"] == 1.0


def test_vector_and_graph_backends() -> None:
    store = InMemoryVectorStore()
    store.upsert(EvidenceItem(source="s", kind="k", ref="r1", snippet="mule network"))
    assert store.search("mule")[0].ref == "r1"
    g = InMemoryGraph()
    g.add_edge("a", "b")
    g.add_edge("a", "old", "2025-01-01")
    assert g.neighbourhood("a", 1, as_of="2026-01-01") == ["b"]
    with pytest.raises(RuntimeError):
        QdrantVectorStore().search("x")
    with pytest.raises(RuntimeError):
        Neo4jGraph().neighbourhood("x")
    with pytest.raises(RuntimeError):
        DoclingParser().parse("x.pdf")


def test_tracer() -> None:
    t = InMemoryTracer()
    with t.span("s"):
        t.log("e")
    assert t.spans == ["s"] and t.events == ["e"]
    assert build_tracer() is not None


def test_integrations() -> None:
    assert MockCoreBanking().post_ledger("a", 1.0, "USD")["posted"] is True
    assert MockIdentity().authenticate("t")["ok"] is True
    assert MockAuthorizer().check("u", "read", "r") is True
    assert EnvSecretStore(env={"K": "v"}).get("K") == "v"
    assert OpenSanctionsProvider().screen("john bad")["match"] is True
    with pytest.raises(RuntimeError):
        FineractClient().post_ledger("a", 1.0, "USD")


def test_sentinel_paths() -> None:
    hot = hot_score({"velocity_1h": 10})
    assert hot["path"] == "hot"
    warm = warm_path({"velocity_1h": 10, "device_shared_count": 5, "merchant_risk": 0.9})
    assert warm["requires_approval"] is True


def test_lexicon_temporal_gaps() -> None:
    kg = LexiconKG()
    kg.add_obligation(
        Obligation(id="o1", text="t", in_force_from="2020-01-01", superseded_on="2025-01-01")
    )
    kg.add_control(Control(id="c1", obligation_id="o1", ok=False))
    assert kg.gaps("2024-01-01") != []
    assert kg.gaps("2026-01-01") == []


def test_lexicon_handle() -> None:
    payload: dict[str, Any] = {
        "as_of": "2024-01-01",
        "obligation_id": "o1",
        "obligations": [{"id": "o1", "text": "t", "in_force_from": "2020-01-01"}],
        "controls": [{"id": "c1", "obligation_id": "o1", "ok": False}],
    }
    result = lexicon_handle(payload)
    assert result["compliant"] is False and result["approval_required"] is True


def test_dispatch_extra_handlers() -> None:
    r = c.post(
        "/ai/fraud_warm_path",
        json={"payload": {"velocity_1h": 10, "device_shared_count": 5, "merchant_risk": 0.9}},
    )
    assert r.status_code == 200 and r.json()["requires_approval"] is True
    r = c.post("/ai/lexicon_map", json={"payload": {"as_of": "2024-01-01", "controls": []}})
    assert r.status_code == 200
