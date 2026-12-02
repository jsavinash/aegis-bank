import pytest
from data_platform.features import FeatureStore
from data_platform.ingest import (
    FeatureStoreAdapter,
    InMemorySink,
    InMemorySource,
    KafkaSource,
    run_ingest,
)


def test_run_ingest_projects_features() -> None:
    source = InMemorySource(
        records=[{"entity": "c1", "amount": 10.0}, {"entity": "c1", "amount": 5.0}]
    )
    sink = InMemorySink()
    features = FeatureStoreAdapter(store=FeatureStore())
    count = run_ingest(source, sink, features)
    assert count == 2
    assert len(sink.records) == 2
    assert features.store.get("c1", "amount") == 5.0


def test_kafka_source_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        KafkaSource().poll()
