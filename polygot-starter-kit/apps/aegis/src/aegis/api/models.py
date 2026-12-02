"""Model training/serving endpoints."""

from __future__ import annotations

from typing import cast

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..ai.serving import InMemoryFeatureStore, default_fraud_server
from ..ai.training import TrainExample

router = APIRouter(prefix="/models", tags=["models"])
server = default_fraud_server()
feature_store = InMemoryFeatureStore()


class TrainRequest(BaseModel):
    name: str
    examples: list[dict[str, object]]


class PredictRequest(BaseModel):
    name: str
    features: dict[str, float]


class FeaturePut(BaseModel):
    entity: str
    features: dict[str, float]


class ServeRequest(BaseModel):
    name: str
    entity: str
    features: list[str]


@router.get("")
def names() -> dict[str, object]:
    return {"models": server.names()}


@router.post("/features")
def put_features(req: FeaturePut) -> dict[str, object]:
    for name, value in req.features.items():
        feature_store.set(req.entity, name, value)
    return {"stored": len(req.features), "entity": req.entity}


@router.post("/serve")
def serve(req: ServeRequest) -> dict[str, object]:
    try:
        score = server.predict_entity(req.name, feature_store, req.entity, req.features)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"name": req.name, "entity": req.entity, "score": round(score, 4)}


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
