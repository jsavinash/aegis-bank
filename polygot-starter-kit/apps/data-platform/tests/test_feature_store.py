import pytest
from data_platform.features import (
    FeatureStore,
    InMemoryFeatureRepository,
    PostgresFeatureRepository,
    build_feature_store,
)


def test_online_offline_parity() -> None:
    store = FeatureStore()
    store.set("c1", "amount", 10.0)
    store.set("c1", "velocity", 2.0)
    snapshot = store.offline_snapshot()
    assert snapshot["default:c1"] == store.entity_features("c1")


def test_build_vector_defaults_missing() -> None:
    store = FeatureStore(repo=InMemoryFeatureRepository())
    store.set("c1", "amount", 5.0)
    vector = store.build_vector("c1", ["amount", "velocity"])
    assert vector == {"amount": 5.0, "velocity": 0.0}


def test_postgres_repo_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        PostgresFeatureRepository().put("c1", "amount", 1.0)
    with pytest.raises(RuntimeError):
        build_feature_store("postgres").get("c1", "amount")


def test_build_feature_store_default() -> None:
    assert build_feature_store() is not None


def test_feature_store_tenant_isolation() -> None:
    store = FeatureStore()
    store.set("c1", "amount", 10.0, tenant="a")
    assert store.get("c1", "amount", tenant="a") == 10.0
    assert store.get("c1", "amount", tenant="b") is None
    assert store.entity_features("c1", tenant="b") == {}
