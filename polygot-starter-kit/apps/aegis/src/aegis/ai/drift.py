"""Drift detection + champion/challenger (shadow) evaluation.

Deterministic and offline. ``DriftDetector`` compares feature means against a
reference window; ``ChampionChallenger`` runs shadow predictions and promotes a
challenger when it outperforms the champion.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class Predictor(Protocol):
    def predict(self, features: dict[str, float]) -> float: ...


@dataclass
class DriftDetector:
    """Population drift vs a reference window (mean-shift score)."""

    _baseline: dict[str, float] = field(default_factory=dict)

    def fit(self, data: list[dict[str, float]]) -> None:
        if not data:
            self._baseline = {}
            return
        keys: set[str] = set()
        for row in data:
            keys.update(row)
        self._baseline = {key: sum(row.get(key, 0.0) for row in data) / len(data) for key in keys}

    def drift(self, data: list[dict[str, float]]) -> float:
        """Return mean absolute mean-shift across features (0 = no drift)."""
        if not self._baseline or not data:
            return 0.0
        keys = set(self._baseline)
        for row in data:
            keys.update(row)
        total = 0.0
        for key in keys:
            current = sum(row.get(key, 0.0) for row in data) / len(data)
            total += abs(current - self._baseline.get(key, 0.0))
        return round(total / max(1, len(keys)), 4)


@dataclass
class Contender:
    name: str
    model: Predictor


@dataclass
class ChampionChallenger:
    """Shadow scoring + promotion."""

    champion: Contender
    challengers: list[Contender] = field(default_factory=list)

    def shadow(self, features: dict[str, float]) -> dict[str, float]:
        scores = {self.champion.name: self.champion.model.predict(features)}
        for challenger in self.challengers:
            scores[challenger.name] = challenger.model.predict(features)
        return scores

    def promote(self, challenger_name: str) -> None:
        """Make ``challenger_name`` the champion; demote the old champion."""
        for index, challenger in enumerate(self.challengers):
            if challenger.name == challenger_name:
                old = self.champion
                self.champion = challenger
                self.challengers[index] = old
                return
        raise KeyError(f"no challenger: {challenger_name}")
