"""Risk-scoring strategies (deterministic rules + model placeholder)."""

from typing import Protocol

from ..models.value_objects import RiskScore


class RiskScorer(Protocol):
    def score(self, signals: dict) -> RiskScore: ...


class RulesScorer:
    """Deterministic rule-based scorer (hot path / fallback)."""

    def score(self, signals: dict) -> RiskScore:
        raw = 0.0
        raw += 0.2 * min(1.0, signals.get("velocity_1h", 0) / 10.0)
        raw += 0.2 * min(1.0, signals.get("device_shared_count", 0) / 5.0)
        raw += 0.2 * (1.0 - min(1.0, signals.get("device_age_days", 365) / 365.0))
        raw += 0.2 * max(0.0, min(1.0, signals.get("merchant_risk", 0.0)))
        raw += 0.2 * min(1.0, signals.get("prior_chargebacks", 0) / 3.0)
        if signals.get("high_risk_jurisdiction"):
            raw = min(1.0, raw + 0.15)
        return RiskScore.from_value(raw)


class ModelScorer:
    """Model-backed scorer; uses a served model when provided, else rules."""

    def __init__(self, fallback: RiskScorer | None = None, served: object = None) -> None:
        self.fallback = fallback or RulesScorer()
        self.served = served

    def score(self, signals: dict) -> RiskScore:
        if self.served is not None:
            features = {
                k: float(v)
                for k, v in signals.items()
                if isinstance(v, (int, float, bool))
            }
            value = float(self.served.predict(features))  # type: ignore[attr-defined]
            return RiskScore.from_value(value)
        return self.fallback.score(signals)