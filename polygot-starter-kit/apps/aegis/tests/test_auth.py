from aegis.app import create_app
from aegis.settings import settings
from fastapi.testclient import TestClient

c = TestClient(create_app())


def test_disabled_mode_allows_all(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "disabled")
    assert c.get("/ai/features").status_code == 200
    assert c.get("/health").status_code == 200


def test_enforce_missing_token_is_401(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "enforce")
    monkeypatch.setattr(settings, "auth_keys", '{"t": ["viewer"]}')
    assert c.get("/ai/features").status_code == 401


def test_enforce_valid_token_is_200(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "enforce")
    monkeypatch.setattr(settings, "auth_keys", '{"t": ["viewer"]}')
    r = c.get("/ai/features", headers={"Authorization": "Bearer t"})
    assert r.status_code == 200


def test_role_gate_forbids_viewer(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "enforce")
    monkeypatch.setattr(settings, "auth_keys", '{"t": ["viewer"]}')
    r = c.post("/investigation/x/approve", headers={"Authorization": "Bearer t"})
    assert r.status_code == 403


def test_role_gate_allows_supervisor(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "enforce")
    monkeypatch.setattr(settings, "auth_keys", '{"t": ["supervisor"]}')
    r = c.post(
        "/investigation/missing/approve",
        headers={"Authorization": "Bearer t", "x-step-up": "true"},
    )
    assert r.status_code == 404  # passed authz + step-up, failed on missing investigation


def test_admin_bypasses_role_gate(monkeypatch) -> None:
    monkeypatch.setattr(settings, "auth_mode", "enforce")
    monkeypatch.setattr(settings, "auth_keys", '{"t": ["admin"]}')
    r = c.post(
        "/investigation/missing/approve",
        headers={"Authorization": "Bearer t", "x-step-up": "true"},
    )
    assert r.status_code == 404
