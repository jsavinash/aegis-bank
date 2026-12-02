"""Training & model registry (Pillar 1) — real, deterministic, dependency-free.

A small logistic-regression trainer (gradient descent) stands in for the PyTorch/HF
pipeline: it actually fits weights from labelled examples, so the training path is
real and testable offline. ``ModelRegistry`` is the MLflow stand-in.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import exp

from ._common import clamp


@dataclass(frozen=True)
class TrainExample:
    features: dict[str, float]
    label: float


@dataclass
class LogisticModel:
    """A fitted logistic model over named numeric features."""

    weights: dict[str, float] = field(default_factory=dict)
    bias: float = 0.0

    def predict(self, features: dict[str, float]) -> float:
        z = self.bias + sum(self.weights.get(k, 0.0) * v for k, v in features.items())
        return 1.0 / (1.0 + exp(-z))

    def fit(
        self, examples: list[TrainExample], *, steps: int = 200, lr: float = 0.1
    ) -> LogisticModel:
        """Batch gradient descent; deterministic given the same inputs."""
        for _ in range(steps):
            grad_w: dict[str, float] = {}
            grad_b = 0.0
            for ex in examples:
                err = self.predict(ex.features) - ex.label
                grad_b += err
                for k, v in ex.features.items():
                    grad_w[k] = grad_w.get(k, 0.0) + err * v
            n = max(1, len(examples))
            self.bias -= lr * grad_b / n
            for k, g in grad_w.items():
                self.weights[k] = self.weights.get(k, 0.0) - lr * g / n
        return self

    def score(self, features: dict[str, float]) -> float:
        return clamp(self.predict(features))


@dataclass
class ModelRegistry:
    """MLflow stand-in: version models with metrics."""

    _models: dict[str, LogisticModel] = field(default_factory=dict)
    _metrics: dict[str, dict[str, float]] = field(default_factory=dict)

    def register(self, name: str, model: LogisticModel, metrics: dict[str, float]) -> None:
        self._models[name] = model
        self._metrics[name] = metrics

    def get(self, name: str) -> LogisticModel | None:
        return self._models.get(name)

    def metrics(self, name: str) -> dict[str, float]:
        return dict(self._metrics.get(name, {}))


def train_fraud_model(examples: list[TrainExample]) -> tuple[LogisticModel, dict[str, float]]:
    """Train a fraud scorer and report simple accuracy on the training set."""
    model = LogisticModel().fit(examples)
    correct = sum(1 for ex in examples if (model.predict(ex.features) >= 0.5) == (ex.label >= 0.5))
    accuracy = correct / max(1, len(examples))
    return model, {"accuracy": round(accuracy, 4), "n": float(len(examples))}
