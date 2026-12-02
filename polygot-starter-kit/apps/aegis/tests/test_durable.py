from dataclasses import dataclass

import pytest
from aegis.agents.audit import AuditSink, InMemoryAuditSink
from aegis.agents.durable import (
    Checkpoint,
    DurableRunner,
    InMemoryCheckpointStore,
    PostgresCheckpointStore,
)
from aegis.agents.graph import CaseGraph, InvestigationOutcome
from aegis.agents.guardrails import GuardrailEngine
from aegis.agents.nodes import Node
from aegis.agents.state import CaseState


@dataclass
class FakeGraph:
    nodes: tuple[Node, ...]
    guardrails: GuardrailEngine
    audit: AuditSink

    def finish(self, state: CaseState) -> InvestigationOutcome:
        return InvestigationOutcome(state=state, outcome="pending_review")


class Flaky:
    def __init__(self) -> None:
        self.calls = 0

    def run(self, state: CaseState) -> CaseState:
        self.calls += 1
        if self.calls == 1:
            raise ValueError("boom")
        state.log("flaky.ok")
        return state


def test_store_latest_and_history() -> None:
    store = InMemoryCheckpointStore()
    store.save(Checkpoint("a", 0, {}))
    store.save(Checkpoint("a", 1, {}))
    store.save(Checkpoint("b", 0, {}))
    assert store.latest("a").step == 1  # type: ignore[union-attr]
    assert len(store.history("a")) == 2
    assert store.latest("zzz") is None


def test_postgres_store_raises() -> None:
    with pytest.raises(RuntimeError):
        PostgresCheckpointStore().save(Checkpoint("a", 0, {}))


def test_durable_runner_checkpoints_every_step() -> None:
    store = InMemoryCheckpointStore()
    runner = DurableRunner(graph=CaseGraph(), store=store)
    state = CaseState(alert_id="d-1", customer_id="cust-1", signals={"structuring": 1.0})
    outcome = runner.run(state)
    assert outcome.outcome == "pending_review"
    assert len(store.history("d-1")) == 5


def test_durable_runner_resumes_from_checkpoint() -> None:
    store = InMemoryCheckpointStore()
    runner = DurableRunner(graph=CaseGraph(), store=store)
    state = CaseState(alert_id="d-2", customer_id="cust-1", signals={"structuring": 1.0})
    runner.run(state)
    before = len(store.history("d-2"))
    runner.run(state)  # resumes at last step -> no new steps
    assert len(store.history("d-2")) == before


def test_durable_runner_retries_flaky_node() -> None:
    flaky = Flaky()
    graph = FakeGraph(nodes=(flaky,), guardrails=GuardrailEngine(), audit=InMemoryAuditSink())
    runner = DurableRunner(graph=graph, store=InMemoryCheckpointStore(), max_retries=3)
    outcome = runner.run(CaseState(alert_id="d-3", customer_id="c"))
    assert outcome.outcome == "pending_review"
    assert flaky.calls == 2
