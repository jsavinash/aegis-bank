import pytest
from aegis.agents.graph import CaseGraph
from aegis.agents.graph_runtime import (
    InMemoryCheckpointer,
    PostgresCheckpointer,
    RuntimeCheckpoint,
    SqliteCheckpointer,
    StateGraph,
)
from aegis.agents.state import CaseState


def _counter_graph(checkpointer):
    builder = StateGraph()
    builder.add_node("a", lambda s: s + 1)
    builder.add_node("b", lambda s: s * 2)
    builder.add_edge("a", "b")
    builder.set_entry("a")
    return builder.compile(
        checkpointer=checkpointer,
        dump=lambda s: {"v": s},
        load=lambda d: d["v"],
    )


def test_state_graph_runs_in_order() -> None:
    graph = _counter_graph(InMemoryCheckpointer())
    assert graph.invoke(1) == 4  # (1+1)*2
    assert [n for n in graph.order] == ["a", "b"]


def test_sqlite_checkpointer_persists_and_resumes() -> None:
    store = SqliteCheckpointer(":memory:")
    graph = _counter_graph(store)
    assert graph.invoke(1, thread_id="t1") == 4
    assert len(store.history("t1")) == 2
    # resume: no new steps, same result
    assert graph.invoke(1, thread_id="t1") == 4
    assert len(store.history("t1")) == 2
    store.close()


def test_postgres_checkpointer_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        PostgresCheckpointer().put("t", RuntimeCheckpoint(step=0, state={}))


def test_case_graph_to_state_graph() -> None:
    graph = CaseGraph().to_state_graph(InMemoryCheckpointer())
    state = CaseState(alert_id="sg-1", customer_id="cust-1", signals={"structuring": 1.0})
    result = graph.invoke(state, thread_id="sg-1")
    assert result.status == "pending_review"
    assert result.requires_approval is True
