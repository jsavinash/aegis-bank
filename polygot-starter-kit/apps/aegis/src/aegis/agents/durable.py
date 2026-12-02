"""Durable execution (LangGraph/Temporal stand-in) with checkpointing + retries.

Wraps a case graph so every node step is checkpointed; a crashed run resumes from
the last checkpoint. Offline uses ``InMemoryCheckpointStore``; production swaps
``PostgresCheckpointStore`` (Temporal/Postgres checkpointer). Nodes are retried up
to ``max_retries`` before the run fails.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol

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
