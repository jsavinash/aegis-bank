"""Temporal knowledge graph (Pillar 3): validity-interval edges.

``TemporalGraph`` stores directed edges with ``valid_from``/``valid_to``; a
superseded edge is never returned for an ``as_of`` after its end. Offline
in-memory; production swaps Neo4j/Graphiti.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TemporalEdge:
    src: str
    dst: str
    valid_from: str
    valid_to: str | None = None


@dataclass
class TemporalGraph:
    """Directed temporal graph with supersession."""

    edges: list[TemporalEdge] = field(default_factory=list)

    def add(self, src: str, dst: str, valid_from: str, valid_to: str | None = None) -> None:
        self.edges.append(TemporalEdge(src, dst, valid_from, valid_to))

    def supersede(self, src: str, dst: str, at: str) -> None:
        """Close any open edge src→dst as of ``at``."""
        for edge in self.edges:
            if edge.src == src and edge.dst == dst and edge.valid_to is None:
                self.edges[self.edges.index(edge)] = TemporalEdge(
                    edge.src, edge.dst, edge.valid_from, at
                )

    def neighbors(self, entity: str, as_of: str) -> list[str]:
        """Return destinations of edges in force at ``as_of``."""
        out: list[str] = []
        for edge in self.edges:
            if edge.src != entity or edge.valid_from > as_of:
                continue
            if edge.valid_to is not None and as_of >= edge.valid_to:
                continue
            out.append(edge.dst)
        return sorted(out)
