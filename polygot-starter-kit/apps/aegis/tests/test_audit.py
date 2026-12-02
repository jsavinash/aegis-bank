import pytest
from aegis.agents.audit import AuditEvent, InMemoryAuditSink, PostgresAuditSink
from aegis.agents.graph import CaseGraph
from aegis.agents.state import CaseState
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_in_memory_sink_is_append_only() -> None:
    sink = InMemoryAuditSink()
    sink.append(AuditEvent(action="a", resource="r1"))
    sink.append(AuditEvent(action="b", resource="r2"))
    assert [e.action for e in sink.for_resource("r1")] == ["a"]
    assert len(sink.all()) == 2


def test_postgres_sink_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        PostgresAuditSink().append(AuditEvent(action="a", resource="r"))


def test_graph_emits_audit_events() -> None:
    graph = CaseGraph()
    state = CaseState(alert_id="audit-1", customer_id="cust-1", signals={"structuring": 1.0})
    outcome = graph.run(state)
    events = graph.audit.for_resource("audit-1")
    actions = [e.action for e in events]
    assert "graph.paused" in actions
    assert any(a.startswith("node.") for a in actions)

    outcome.state.approved = True
    graph.resume(outcome.state)
    assert "graph.filed" in [e.action for e in graph.audit.for_resource("audit-1")]


def test_audit_endpoint() -> None:
    c.post(
        "/investigation/start",
        json={"alert_id": "audit-2", "customer_id": "cust-1", "signals": {"structuring": 1.0}},
    )
    r = c.get("/investigation/audit-2/audit")
    assert r.status_code == 200
    body = r.json()
    assert any(e["action"] == "graph.paused" for e in body)
    assert all(e["resource"] == "audit-2" for e in body)


def test_audit_endpoint_missing_404() -> None:
    assert c.get("/investigation/nope/audit").status_code == 404
