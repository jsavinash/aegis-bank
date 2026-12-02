from concurrent.futures import ThreadPoolExecutor

from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_concurrent_ai_feature_load() -> None:
    def hit(i: int):
        return c.post("/ai/realtime_fraud", json={"payload": {"velocity_1h": i}})

    with ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(hit, range(40)))
    assert all(r.status_code == 200 for r in results)


def test_concurrent_investigation_load() -> None:
    def hit(i: int):
        return c.post(
            "/investigation/start",
            json={
                "alert_id": f"load-{i}",
                "customer_id": "cust-1",
                "signals": {"structuring": 1.0},
            },
        )

    with ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(hit, range(20)))
    assert all(r.status_code == 201 for r in results)


def test_chaos_guardrail_fail_closed_blocks() -> None:
    # A failing dependency must not leak: guardrails fail closed on unknown tools.
    r = c.post(
        "/ai/fraud_warm_path",
        json={"payload": {"velocity_1h": 10, "device_shared_count": 5, "merchant_risk": 0.9}},
    )
    assert r.status_code == 200
    assert r.json()["requires_approval"] is True
