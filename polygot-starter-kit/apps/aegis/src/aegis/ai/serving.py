"""Model serving (Pillar 1/5): train, version, and serve real models.

``ModelServer`` trains a ``LogisticModel`` on labelled examples, versions it in the
``ModelRegistry`` (MLflow stand-in), and serves predictions. ``ModelScorer`` can
delegate to a served model instead of rules. Offline and deterministic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .training import LogisticModel, ModelRegistry, TrainExample, train_fraud_model


class FeatureStore(Protocol):
    """Minimal online feature store the serving layer reads from."""

    def entity_features(self, entity: str) -> dict[str, float]: ...


@dataclass
class InMemoryFeatureStore:
    """Offline feature store (swap for Feast/Postgres)."""

    _data: dict[str, dict[str, float]] = field(default_factory=dict)

    def set(self, entity: str, feature: str, value: float) -> None:
        self._data.setdefault(entity, {})[feature] = value

    def entity_features(self, entity: str) -> dict[str, float]:
        return dict(self._data.get(entity, {}))


@dataclass
class ServedModel:
    """A versioned, queryable model."""

    name: str
    version: int
    model: LogisticModel

    def predict(self, features: dict[str, float]) -> float:
        return self.model.score(features)


@dataclass
class ModelServer:
    """Train + serve models with versioning."""

    registry: ModelRegistry = field(default_factory=ModelRegistry)
    _served: dict[str, ServedModel] = field(default_factory=dict)
    _versions: dict[str, int] = field(default_factory=dict)

    def train(self, name: str, examples: list[TrainExample]) -> ServedModel:
        model, metrics = train_fraud_model(examples)
        version = self._versions.get(name, 0) + 1
        self._versions[name] = version
        served = ServedModel(name=name, version=version, model=model)
        self._served[name] = served
        self.registry.register(f"{name}@{version}", model, metrics)
        return served

    def predict(self, name: str, features: dict[str, float]) -> float:
        served = self._served.get(name)
        if served is None:
            raise KeyError(f"no served model: {name}")
        return served.predict(features)

    def get(self, name: str) -> ServedModel | None:
        return self._served.get(name)

    def names(self) -> list[str]:
        return sorted(self._served)

    def predict_entity(
        self, name: str, store: FeatureStore, entity: str, features: list[str]
    ) -> float:
        """Registry -> serving: pull the entity's features and score with the model."""
        served = self._served.get(name)
        if served is None:
            raise KeyError(f"no served model: {name}")
        online = store.entity_features(entity)
        vector = {feature: online.get(feature, 0.0) for feature in features}
        return served.predict(vector)


def default_fraud_server() -> ModelServer:
    """A server pre-trained on a small separable fraud set (deterministic)."""
    examples = [
        TrainExample(features={"velocity_1h": 1.0, "merchant_risk": 0.9}, label=1.0),
        TrainExample(features={"velocity_1h": 0.0, "merchant_risk": 0.0}, label=0.0),
        TrainExample(features={"velocity_1h": 0.8, "merchant_risk": 0.7}, label=1.0),
        TrainExample(features={"velocity_1h": 0.1, "merchant_risk": 0.1}, label=0.0),
    ]
    server = ModelServer()
    server.train("fraud", examples)
    return server
