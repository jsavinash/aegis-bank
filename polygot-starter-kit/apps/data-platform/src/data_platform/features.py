"""Feature store (Pillar 1): online/offline parity with a persistence port.

``FeatureStore`` reads/writes online features through a ``FeatureRepository``
(in-memory default, Postgres swap) and can emit an offline snapshot that is
identical to the online view (no train/serve skew). ``build_vector`` produces the
feature dict a served model consumes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class FeatureRepository(Protocol):
    def put(self, entity: str, feature: str, value: float) -> None: ...
    def get(self, entity: str, feature: str) -> float | None: ...
    def all(self) -> dict[str, dict[str, float]]: ...


@dataclass
class InMemoryFeatureRepository:
    """Offline default: nested dict store."""

    _data: dict[str, dict[str, float]] = field(default_factory=dict)

    def put(self, entity: str, feature: str, value: float) -> None:
        self._data.setdefault(entity, {})[feature] = value

    def get(self, entity: str, feature: str) -> float | None:
        return self._data.get(entity, {}).get(feature)

    def all(self) -> dict[str, dict[str, float]]:
        return {entity: dict(features) for entity, features in self._data.items()}


class PostgresFeatureRepository:
    """Production online store (Postgres `feature_values`)."""

    def put(self, entity: str, feature: str, value: float) -> None:
        raise RuntimeError(
            "Postgres feature repo not configured offline; use InMemoryFeatureRepository"
        )

    def get(self, entity: str, feature: str) -> float | None:
        raise RuntimeError(
            "Postgres feature repo not configured offline; use InMemoryFeatureRepository"
        )

    def all(self) -> dict[str, dict[str, float]]:
        raise RuntimeError(
            "Postgres feature repo not configured offline; use InMemoryFeatureRepository"
        )


@dataclass
class FeatureStore:
    """Online store with offline parity + serving vector builder."""

    repo: FeatureRepository = field(default_factory=InMemoryFeatureRepository)

    @staticmethod
    def _key(tenant: str, entity: str) -> str:
        return f"{tenant}:{entity}"

    def set(self, entity: str, feature: str, value: float, tenant: str = "default") -> None:
        self.repo.put(self._key(tenant, entity), feature, value)

    def get(
        self, entity: str, feature: str, default: float | None = None, tenant: str = "default"
    ) -> float | None:
        value = self.repo.get(self._key(tenant, entity), feature)
        return default if value is None else value

    def get_many(
        self, entity: str, features: list[str], tenant: str = "default"
    ) -> dict[str, float]:
        online = self.entity_features(entity, tenant)
        return {name: online.get(name, 0.0) for name in features}

    def entity_features(self, entity: str, tenant: str = "default") -> dict[str, float]:
        return dict(self.repo.all().get(self._key(tenant, entity), {}))

    def offline_snapshot(self) -> dict[str, dict[str, float]]:
        """Offline view identical to online (parity)."""
        return self.repo.all()

    def build_vector(
        self, entity: str, features: list[str], tenant: str = "default"
    ) -> dict[str, float]:
        """Feature dict for a served model; missing features default to 0.0."""
        online = self.entity_features(entity, tenant)
        return {name: online.get(name, 0.0) for name in features}


def build_feature_store(provider: str = "memory") -> FeatureStore:
    if provider == "postgres":
        return FeatureStore(repo=PostgresFeatureRepository())
    return FeatureStore()
