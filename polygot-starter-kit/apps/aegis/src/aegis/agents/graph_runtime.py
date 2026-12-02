"""A LangGraph-style ``StateGraph`` runtime with a persistent checkpointer.

``StateGraph`` builds a linear (or branching) node graph; ``CompiledGraph.invoke``
runs it, saving a checkpoint after every super-step. ``SqliteCheckpointer`` gives
real, offline persistence (stdlib ``sqlite3``); ``PostgresCheckpointer`` is the
production swap (same SQL). A run can resume from the last checkpoint.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol, TypeVar

StateT = TypeVar("StateT")
NodeFn = Callable[[Any], Any]


@dataclass(frozen=True)
class RuntimeCheckpoint:
    step: int
    state: dict[str, Any]


class Checkpointer(Protocol):
    def put(self, thread_id: str, checkpoint: RuntimeCheckpoint) -> None: ...
    def get(self, thread_id: str) -> RuntimeCheckpoint | None: ...
    def history(self, thread_id: str) -> list[RuntimeCheckpoint]: ...


@dataclass
class InMemoryCheckpointer:
    _data: dict[str, list[RuntimeCheckpoint]] = field(default_factory=dict)

    def put(self, thread_id: str, checkpoint: RuntimeCheckpoint) -> None:
        self._data.setdefault(thread_id, []).append(checkpoint)

    def get(self, thread_id: str) -> RuntimeCheckpoint | None:
        entries = self._data.get(thread_id, [])
        return entries[-1] if entries else None

    def history(self, thread_id: str) -> list[RuntimeCheckpoint]:
        return list(self._data.get(thread_id, []))


class SqliteCheckpointer:
    """Real persistent checkpointer using the stdlib sqlite3 (offline)."""

    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS checkpoints "
            "(thread_id TEXT, step INTEGER, state TEXT, PRIMARY KEY (thread_id, step))"
        )
        self._conn.commit()

    def put(self, thread_id: str, checkpoint: RuntimeCheckpoint) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO checkpoints (thread_id, step, state) VALUES (?, ?, ?)",
            (thread_id, checkpoint.step, json.dumps(checkpoint.state)),
        )
        self._conn.commit()

    def get(self, thread_id: str) -> RuntimeCheckpoint | None:
        row = self._conn.execute(
            "SELECT step, state FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1",
            (thread_id,),
        ).fetchone()
        if row is None:
            return None
        return RuntimeCheckpoint(step=int(row[0]), state=json.loads(row[1]))

    def history(self, thread_id: str) -> list[RuntimeCheckpoint]:
        rows = self._conn.execute(
            "SELECT step, state FROM checkpoints WHERE thread_id = ? ORDER BY step ASC",
            (thread_id,),
        ).fetchall()
        return [RuntimeCheckpoint(step=int(r[0]), state=json.loads(r[1])) for r in rows]

    def close(self) -> None:
        self._conn.close()


class PostgresCheckpointer:
    """Production checkpointer (Postgres); same SQL as sqlite."""

    def __init__(self, dsn: str = "postgresql://localhost/aegis") -> None:
        self.dsn = dsn

    def _conn(self) -> Any:
        try:
            import psycopg  # type: ignore[import-not-found]  # lazy
        except ImportError as exc:
            raise RuntimeError("psycopg not installed offline; use SqliteCheckpointer") from exc
        return psycopg.connect(self.dsn)

    def put(self, thread_id: str, checkpoint: RuntimeCheckpoint) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO checkpoints (thread_id, step, state) VALUES (%s, %s, %s) "
                "ON CONFLICT (thread_id, step) DO UPDATE SET state = EXCLUDED.state",
                (thread_id, checkpoint.step, json.dumps(checkpoint.state)),
            )

    def get(self, thread_id: str) -> RuntimeCheckpoint | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT step, state FROM checkpoints "
                "WHERE thread_id = %s ORDER BY step DESC LIMIT 1",
                (thread_id,),
            ).fetchone()
        if row is None:
            return None
        return RuntimeCheckpoint(step=int(row[0]), state=json.loads(row[1]))

    def history(self, thread_id: str) -> list[RuntimeCheckpoint]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT step, state FROM checkpoints WHERE thread_id = %s ORDER BY step ASC",
                (thread_id,),
            ).fetchall()
        return [RuntimeCheckpoint(step=int(r[0]), state=json.loads(r[1])) for r in rows]


class StateGraph:
    """Builder for a node graph (LangGraph-shaped)."""

    def __init__(self) -> None:
        self._nodes: dict[str, NodeFn] = {}
        self._edges: dict[str, str] = {}
        self._entry: str | None = None

    def add_node(self, name: str, fn: NodeFn) -> StateGraph:
        self._nodes[name] = fn
        return self

    def add_edge(self, start: str, end: str) -> StateGraph:
        self._edges[start] = end
        return self

    def set_entry(self, name: str) -> StateGraph:
        self._entry = name
        return self

    def compile(
        self,
        checkpointer: Checkpointer | None = None,
        dump: Callable[[Any], dict[str, Any]] | None = None,
        load: Callable[[dict[str, Any]], Any] | None = None,
    ) -> CompiledGraph:
        if self._entry is None:
            raise ValueError("entry point not set")
        order: list[str] = []
        current: str | None = self._entry
        while current is not None:
            order.append(current)
            current = self._edges.get(current)
        return CompiledGraph(order, [self._nodes[n] for n in order], checkpointer, dump, load)


class CompiledGraph:
    """A compiled, runnable graph with optional checkpointing."""

    def __init__(
        self,
        order: list[str],
        nodes: list[NodeFn],
        checkpointer: Checkpointer | None,
        dump: Callable[[Any], dict[str, Any]] | None,
        load: Callable[[dict[str, Any]], Any] | None,
    ) -> None:
        self.order = order
        self.nodes = nodes
        self.checkpointer = checkpointer
        self.dump = dump
        self.load = load

    def invoke(self, state: Any, thread_id: str = "default") -> Any:
        start = 0
        if self.checkpointer is not None:
            checkpoint = self.checkpointer.get(thread_id)
            if checkpoint is not None:
                start = checkpoint.step + 1
                if self.load is not None:
                    state = self.load(checkpoint.state)
        for index in range(start, len(self.nodes)):
            state = self.nodes[index](state)
            if self.checkpointer is not None and self.dump is not None:
                self.checkpointer.put(
                    thread_id, RuntimeCheckpoint(step=index, state=self.dump(state))
                )
        return state
