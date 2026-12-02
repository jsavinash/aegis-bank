from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_openapi_contract_paths() -> None:
    spec = create_app().openapi()
    paths = set(spec["paths"])
    assert "/ai/{key}" in paths
    assert "/investigation/start" in paths
    assert "/core/ledger" in paths
    assert "/models" in paths
    assert "/supervisor/run" in paths


def test_error_envelope() -> None:
    r = c.get("/cases/00000000-0000-0000-0000-00000000dead")
    assert r.status_code == 404
    body = r.json()
    assert body["error"]["code"] == 404
    assert "message" in body["error"]


def test_validation_error_envelope() -> None:
    r = c.post("/core/ledger", json={"amount": "not-a-number"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == 422


def test_idempotency_rejects_duplicate() -> None:
    headers = {"Idempotency-Key": "idem-1"}
    first = c.post(
        "/core/ledger",
        json={"account_id": "acc-idem", "amount": 5.0},
        headers=headers,
    )
    assert first.status_code == 201
    second = c.post(
        "/core/ledger",
        json={"account_id": "acc-idem", "amount": 5.0},
        headers=headers,
    )
    assert second.status_code == 409
    assert second.json()["error"]["code"] == 409


def test_pagination_envelope() -> None:
    c.post("/core/ledger", json={"account_id": "acc-page", "amount": 1.0})
    r = c.get("/core/entries?limit=1&offset=0")
    body = r.json()
    assert "items" in body and "total" in body and "limit" in body
    assert len(body["items"]) <= 1
