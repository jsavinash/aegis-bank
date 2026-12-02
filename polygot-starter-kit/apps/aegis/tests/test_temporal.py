from typing import Any

import pytest
from aegis.agents.durable import (
    InMemoryCheckpointStore,
    TemporalClient,
    Workflow,
    WorkflowStep,
)


class _Increment:
    def run(self, ctx: dict[str, Any]) -> dict[str, Any]:
        return {**ctx, "value": ctx.get("value", 0) + 1}


class _Double:
    def run(self, ctx: dict[str, Any]) -> dict[str, Any]:
        return {**ctx, "value": ctx["value"] * 2}


class _Flaky:
    def __init__(self) -> None:
        self.calls = 0

    def run(self, ctx: dict[str, Any]) -> dict[str, Any]:
        self.calls += 1
        if self.calls == 1:
            raise ValueError("boom")
        return {**ctx, "value": ctx.get("value", 0) + 5}


def _workflow(store, steps):
    return Workflow(steps=steps, store=store, max_retries=3)


def test_workflow_runs_activities_in_order() -> None:
    store = InMemoryCheckpointStore()
    wf = _workflow(store, [WorkflowStep("inc", _Increment()), WorkflowStep("dbl", _Double())])
    result = wf.run("wf-1", {"value": 1})
    assert result["value"] == 4  # (1+1)*2
    assert len(wf.history("wf-1")) == 2


def test_workflow_retries_flaky_activity() -> None:
    flaky = _Flaky()
    wf = _workflow(InMemoryCheckpointStore(), [WorkflowStep("flaky", flaky)])
    result = wf.run("wf-2", {"value": 0})
    assert result["value"] == 5
    assert flaky.calls == 2


def test_workflow_resumes_from_checkpoint() -> None:
    store = InMemoryCheckpointStore()
    wf = _workflow(store, [WorkflowStep("inc", _Increment())])
    wf.run("wf-3", {"value": 0})
    before = len(wf.history("wf-3"))
    wf.run("wf-3", {"value": 0})
    assert len(wf.history("wf-3")) == before


def test_temporal_client_build_and_start() -> None:
    client = TemporalClient()
    payload = client.build_start("wf-4", "InvestigationWorkflow", {"alert": "a1"})
    assert payload["workflowId"] == "wf-4"
    with pytest.raises(RuntimeError):
        client.start("wf-4", "InvestigationWorkflow", {})
