"""Central AI dispatch API: catalog + run any of the 46 AI use cases.

Endpoints:
- ``GET  /ai/features``        list every AI feature with governance metadata
- ``GET  /ai/features/{key}``  one feature
- ``POST /ai/{key}``           run a feature handler on a JSON payload
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import (
    compliance,
    fraud,
    lending,
    lexicon,
    markets,
    ops,
    payments,
    sentinel,
    servicing,
    wealth,
)
from ._common import Handler
from .registry import FEATURES, feature_index

router = APIRouter(prefix="/ai", tags=["ai"])

_HANDLERS: dict[str, Handler] = {}
for _module in (
    servicing,
    fraud,
    compliance,
    lending,
    wealth,
    payments,
    ops,
    markets,
    sentinel,
    lexicon,
):
    _HANDLERS.update(_module.HANDLERS)

_INDEX = feature_index()


class RunRequest(BaseModel):
    payload: dict[str, Any] = Field(default_factory=dict)


@router.get("/features")
def list_features() -> list[dict[str, object]]:
    return [f.__dict__ for f in FEATURES]


@router.get("/features/{key}")
def get_feature(key: str) -> dict[str, object]:
    feature = _INDEX.get(key)
    if feature is None:
        raise HTTPException(status_code=404, detail=f"unknown feature: {key}")
    return feature.__dict__


@router.post("/{key}")
def run_feature(key: str, req: RunRequest) -> dict[str, Any]:
    handler = _HANDLERS.get(key)
    if handler is None:
        raise HTTPException(status_code=404, detail=f"no handler for feature: {key}")
    return handler(req.payload)


def registered_keys() -> set[str]:
    """Return the set of feature keys with a handler (used by tests)."""
    return set(_HANDLERS)
