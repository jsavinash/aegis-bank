"""Durable execution (LangGraph/Temporal stand-in) with checkpointing + retries.

Wraps a case graph so every node step is checkpointed; a crashed run resumes from
the last checkpoint. Offline uses ``InMemoryCheckpointStore``; production swaps
``PostgresCheckpointStore`` (Temporal/Postgres checkpointer). Nodes are retried up
to ``max_retries`` before the run fails.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol

from .audit import AuditEvent, AuditSink
from .graph import InvestigationOutcome
from .guardrails import GuardrailEngine
from .nodes import Node
from .state import CaseState


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Checkpoint:
    """A persisted step snapshot."""

    alert_id: str
    step: int
    state: dict[str, object]
    created_at: datetime = field(default_factory=_now)


class CheckpointStore(Protocol):
    def save(self, checkpoint: Checkpoint) -> None: ...
    def latest(self, alert_id: str) -> Checkpoint | None: ...
    def history(self, alert_id: str) -> list[Checkpoint]: ...


@dataclass
class InMemoryCheckpointStore:
    """Offline default: append-only checkpoint log."""

    _checkpoints: list[Checkpoint] = field(default_factory=list)

    def save(self, checkpoint: Checkpoint) -> None:
        self._checkpoints.append(checkpoint)

    def latest(self, alert_id: str) -> Checkpoint | None:
        for checkpoint in reversed(self._checkpoints):
            if checkpoint.alert_id == alert_id:
                return checkpoint
        return None

    def history(self, alert_id: str) -> list[Checkpoint]:
        return [c for c in self._checkpoints if c.alert_id == alert_id]


class PostgresCheckpointStore:
    """Production checkpointer (Postgres/Temporal)."""

    def save(self, checkpoint: Checkpoint) -> None:
        raise RuntimeError(
            "Postgres checkpoint store not configured offline; use InMemoryCheckpointStore"
        )

    def latest(self, alert_id: str) -> Checkpoint | None:
        raise RuntimeError(
            "Postgres checkpoint store not configured offline; use InMemoryCheckpointStore"
        )

    def history(self, alert_id: str) -> list[Checkpoint]:
        raise RuntimeError(
            "Postgres checkpoint store not configured offline; use InMemoryCheckpointStore"
        )


class GraphLike(Protocol):
    nodes: tuple[Node, ...]
    guardrails: GuardrailEngine
    audit: AuditSink

    def finish(self, state: CaseState) -> InvestigationOutcome: ...


@dataclass
class DurableRunner:
    """Run a graph with checkpointing, retries, and crash-resume."""

    graph: GraphLike
    store: CheckpointStore
    max_retries: int = 3

    def run(self, state: CaseState) -> InvestigationOutcome:
        start = 0
        checkpoint = self.store.latest(state.alert_id)
        if checkpoint is not None:
            state = CaseState.model_validate(checkpoint.state)
            start = checkpoint.step + 1
        nodes = self.graph.nodes
        for index in range(start, len(nodes)):
            node = nodes[index]
            for attempt in range(self.max_retries):
                try:
                    state = node.run(state)
                    break
                except Exception:
                    if attempt == self.max_retries - 1:
                        raise
            self.graph.audit.append(_node_event(state, node))
            self.store.save(Checkpoint(state.alert_id, index, state.model_dump()))
        return self.graph.finish(state)


def _node_event(state: CaseState, node: Node) -> AuditEvent:
    return AuditEvent(
        action=f"node.{type(node).__name__}",
        resource=state.alert_id,
        metadata={"status": state.status},
    )


class Activity(Protocol):
    """A durable activity: a unit of work that can be retried."""

    def run(self, ctx: dict[str, Any]) -> dict[str, Any]: ...


@dataclass(frozen=True)
class WorkflowStep:
    name: str
    activity: Activity


@dataclass
class Workflow:
    """A Temporal-style workflow: ordered activities with retries + checkpoints."""

    steps: list[WorkflowStep]
    store: CheckpointStore
    max_retries: int = 3

    def run(self, workflow_id: str, ctx: dict[str, Any] | None = None) -> dict[str, Any]:
        state: dict[str, Any] = dict(ctx or {})
        start = 0
        checkpoint = self.store.latest(workflow_id)
        if checkpoint is not None:
            state = dict(checkpoint.state)
            start = checkpoint.step + 1
        for index in range(start, len(self.steps)):
            step = self.steps[index]
            for attempt in range(self.max_retries):
                try:
                    state = step.activity.run(state)
                    break
                except Exception:
                    if attempt == self.max_retries - 1:
                        raise
            self.store.save(Checkpoint(workflow_id, index, state))
        return state

    def history(self, workflow_id: str) -> list[Checkpoint]:
        return self.store.history(workflow_id)


@dataclass
class TemporalClient:
    """Production Temporal client; ``build_start`` is testable offline."""

    address: str = "localhost:7233"

    def build_start(
        self, workflow_id: str, workflow_name: str, args: dict[str, Any]
    ) -> dict[str, Any]:
        return {
            "workflowId": workflow_id,
            "workflowType": workflow_name,
            "taskQueue": "aegis",
            "input": args,
        }

    def start(self, workflow_id: str, workflow_name: str, args: dict[str, Any]) -> None:
        raise RuntimeError("Temporal not reachable offline; use Workflow")
