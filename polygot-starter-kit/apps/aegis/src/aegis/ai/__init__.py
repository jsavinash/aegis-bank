"""Aegis AI feature plane: all 46 documented AI use cases as runnable handlers.

Each use case from `aegis-documentation/01-business-and-strategy/14_feature_catalog.md`
(§"AI Use Cases (as features)") is implemented as a deterministic, offline-safe
handler behind a single dispatch API (`/ai/{feature_key}`). Production swaps the
heuristic for a model; the contract is unchanged.
"""

from .registry import FEATURES, Feature, feature_index

__all__ = ["FEATURES", "Feature", "feature_index"]
