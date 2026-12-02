"""Model training/serving endpoints."""

from __future__ import annotations

from typing import cast

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..ai.serving import default_fraud_server
from ..ai.training import TrainExample

router = APIRouter(prefix="/models", tags=["models"])
server = default_fraud_server()


class TrainRequest(BaseModel):
    name: str
    examples: list[dict[str, object]]


class PredictRequest(BaseModel):
    name: str
    features: dict[str, float]


@router.get("")
def names() -> dict[str, object]:
    return {"models": server.names()}


@router.post("/train", status_code=201)
def train(req: TrainRequest) -> dict[str, object]:
    examples = [
        TrainExample(
            features=cast(dict[str, float], e.get("features", {})),
            label=float(cast(float, e.get("label", 0.0))),
        )
        for e in req.examples
    ]
    served = server.train(req.name, examples)
    return {"name": served.name, "version": served.version}


@router.post("/predict")
def predict(req: PredictRequest) -> dict[str, object]:
    try:
        score = server.predict(req.name, req.features)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"name": req.name, "score": round(score, 4)}
