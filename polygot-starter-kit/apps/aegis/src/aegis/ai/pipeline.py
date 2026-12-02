"""End-to-end training pipeline: split -> train -> evaluate -> register.

Deterministic and offline. Production swaps the ``LogisticModel`` for a PyTorch/HF
model and the registry for MLflow; the interface is unchanged.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .metrics import classification_metrics
from .training import LogisticModel, ModelRegistry, TrainExample


@dataclass
class Dataset:
    """A labelled dataset with a deterministic train/test split."""

    examples: list[TrainExample]
    seed: int = 42

    def split(self, test_ratio: float = 0.25) -> tuple[list[TrainExample], list[TrainExample]]:
        if not self.examples:
            return [], []
        shuffled = list(self.examples)
        random.Random(self.seed).shuffle(shuffled)
        n_test = max(1, int(len(shuffled) * test_ratio))
        return shuffled[n_test:], shuffled[:n_test]


@dataclass
class TrainingReport:
    name: str
    version: int
    metrics: dict[str, float]
    model: LogisticModel


@dataclass
class TrainingPipeline:
    """Train, evaluate, and version a model."""

    registry: ModelRegistry = field(default_factory=ModelRegistry)
    _versions: dict[str, int] = field(default_factory=dict)

    def run(self, name: str, dataset: Dataset, test_ratio: float = 0.25) -> TrainingReport:
        train, test = dataset.split(test_ratio)
        model = LogisticModel().fit(train)
        labels = [1 if ex.label >= 0.5 else 0 for ex in test]
        preds = [1 if model.predict(ex.features) >= 0.5 else 0 for ex in test]
        metrics = classification_metrics(labels, preds)
        version = self._versions.get(name, 0) + 1
        self._versions[name] = version
        self.registry.register(f"{name}@{version}", model, metrics)
        return TrainingReport(name=name, version=version, metrics=metrics, model=model)
