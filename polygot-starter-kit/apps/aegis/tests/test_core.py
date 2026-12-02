import pytest
from aegis.ai.integrations import FineractClient, MockCoreBanking
from aegis.app import create_app
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_ledger_double_entry_balance() -> None:
    core = MockCoreBanking()
    core.post_ledger("acc-1", 100.0, "USD", "credit")
    core.post_ledger("acc-1", 30.0, "USD", "debit")
    assert core.balance("acc-1") == 70.0
    assert len(core.entries()) == 2


def test_ledger_rejects_negative() -> None:
    core = MockCoreBanking()
    with pytest.raises(ValueError):
        core.post_ledger("acc-1", -5.0, "USD")


def test_fineract_payload_builds_offline() -> None:
    payload = FineractClient().build_payload("acc-1", 10.0, "USD", "debit")
    assert payload["accountId"] == "acc-1"
    assert payload["transactionType"] == "debit"
    with pytest.raises(RuntimeError):
        FineractClient().post_ledger("acc-1", 10.0, "USD")


def test_core_endpoints() -> None:
    r = c.post("/core/ledger", json={"account_id": "acc-2", "amount": 50.0, "direction": "credit"})
    assert r.status_code == 201 and r.json()["balance"] == 50.0
    assert c.get("/core/balance/acc-2").json()["balance"] == 50.0
    assert c.post("/core/ledger", json={"account_id": "acc-2", "amount": -1.0}).status_code == 400
    assert len(c.get("/core/entries").json()) >= 1
