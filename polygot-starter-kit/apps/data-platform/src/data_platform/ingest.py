"""Data ingestion adapters (Kafka + Iceberg + Feast) with offline defaults.

The production path is Kafka/Flink -> Feast -> Iceberg. Offline uses in-memory
source/sink. Constructing a remote adapter never needs the service; polling/writing
without it raises a clear error.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .features import FeatureStore


class EventSource(Protocol):
    def poll(self) -> list[dict[str, object]]: ...


@dataclass
class InMemorySource:
    """Offline default: a fixed batch of records."""

    records: list[dict[str, object]] = field(default_factory=list)

    def poll(self) -> list[dict[str, object]]:
        batch, self.records = self.records, []
        return batch


class KafkaSource:
    """Production event source (Kafka + Flink)."""

    def __init__(self, topic: str = "transactions", bootstrap: str = "localhost:9092") -> None:
        self.topic = topic
        self.bootstrap = bootstrap

    def poll(self) -> list[dict[str, object]]:
        raise RuntimeError("Kafka not reachable offline; use InMemorySource")


class EventSink(Protocol):
    def write(self, records: list[dict[str, object]]) -> None: ...


@dataclass
class InMemorySink:
    """Offline default: collect records in memory."""

    records: list[dict[str, object]] = field(default_factory=list)

    def write(self, records: list[dict[str, object]]) -> None:
        self.records.extend(records)


class IcebergSink:
    """Production lakehouse sink (Iceberg on S3)."""

    def __init__(self, table: str = "aegis.transactions") -> None:
        self.table = table

    def write(self, records: list[dict[str, object]]) -> None:
        raise RuntimeError("Iceberg not reachable offline; use InMemorySink")


@dataclass
class FeatureStoreAdapter:
    """Project events into the online/offline feature store (Feast stand-in)."""

    store: FeatureStore = field(default_factory=FeatureStore)

    def apply(self, records: list[dict[str, object]], entity_key: str = "entity") -> None:
        for record in records:
            entity = str(record.get(entity_key, "default"))
            for name, value in record.items():
                if isinstance(value, (int, float)):
                    self.store.set(entity, name, float(value))


def run_ingest(
    source: EventSource,
    sink: EventSink,
    features: FeatureStoreAdapter,
) -> int:
    """One ingestion cycle: poll -> write -> project to features. Returns count."""
    records = source.poll()
    sink.write(records)
    features.apply(records)
    return len(records)
