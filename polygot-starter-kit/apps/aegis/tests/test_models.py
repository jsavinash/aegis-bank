from aegis.ai.serving import ModelServer, default_fraud_server
from aegis.ai.training import TrainExample
from aegis.app import create_app
from aegis.strategies.risk_strategy import ModelScorer
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_default_server_separates_classes() -> None:
    server = default_fraud_server()
    risky = server.predict("fraud", {"velocity_1h": 1.0, "merchant_risk": 0.9})
    safe = server.predict("fraud", {"velocity_1h": 0.0, "merchant_risk": 0.0})
    assert risky > safe


def test_model_scorer_uses_served_model() -> None:
    server = default_fraud_server()
    served = server.get("fraud")
    scorer = ModelScorer(served=served)
    score = scorer.score({"velocity_1h": 1.0, "merchant_risk": 0.9})
    assert 0.0 <= score.value <= 1.0
    assert score.level.value in {"low", "medium", "high", "critical"}


def test_server_train_new_model() -> None:
    server = ModelServer()
    served = server.train(
        "demo",
        [
            TrainExample(features={"x": 1.0}, label=1.0),
            TrainExample(features={"x": 0.0}, label=0.0),
        ],
    )
    assert served.version == 1
    assert server.predict("demo", {"x": 1.0}) > server.predict("demo", {"x": 0.0})


def test_models_api() -> None:
    assert "fraud" in c.get("/models").json()["models"]
    r = c.post("/models/predict", json={"name": "fraud", "features": {"velocity_1h": 1.0}})
    assert r.status_code == 200 and 0.0 <= r.json()["score"] <= 1.0
    assert c.post("/models/predict", json={"name": "nope", "features": {}}).status_code == 404
    r = c.post(
        "/models/train",
        json={"name": "m2", "examples": [{"features": {"x": 1.0}, "label": 1.0}]},
    )
    assert r.status_code == 201 and r.json()["version"] == 1


def test_registry_to_serving_uses_feature_store() -> None:
    from aegis.ai.serving import InMemoryFeatureStore

    server = default_fraud_server()
    store = InMemoryFeatureStore()
    store.set("c1", "velocity_1h", 1.0)
    store.set("c1", "merchant_risk", 0.9)
    score = server.predict_entity("fraud", store, "c1", ["velocity_1h", "merchant_risk"])
    assert 0.0 <= score <= 1.0


def test_models_serve_endpoint() -> None:
    c.post(
        "/models/features",
        json={"entity": "c2", "features": {"velocity_1h": 1.0, "merchant_risk": 0.9}},
    )
    r = c.post(
        "/models/serve",
        json={"name": "fraud", "entity": "c2", "features": ["velocity_1h", "merchant_risk"]},
    )
    assert r.status_code == 200
    assert 0.0 <= r.json()["score"] <= 1.0
    assert (
        c.post("/models/serve", json={"name": "nope", "entity": "c2", "features": []}).status_code
        == 404
    )
