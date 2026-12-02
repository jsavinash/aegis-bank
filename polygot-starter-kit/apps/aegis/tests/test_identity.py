import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.security.authz import MockAuthorizer, OPAAuthorizer, build_authorizer
from aegis.security.identity import (
    JwtVerifier,
    KeycloakIdentity,
    OryIdentity,
    build_identity,
)
from aegis.security.stepup import StepUpStore


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length))
        allow = payload["input"]["action"] == "read"
        data = json.dumps({"result": allow}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture()
def opa_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_jwt_sign_verify_roundtrip() -> None:
    token = JwtVerifier.sign({"sub": "u1", "realm_access": {"roles": ["supervisor"]}}, "secret")
    claims = JwtVerifier.verify(token, "secret")
    assert claims["sub"] == "u1"


def test_jwt_rejects_tampered() -> None:
    token = JwtVerifier.sign({"sub": "u1"}, "secret")
    with pytest.raises(ValueError):
        JwtVerifier.verify(token + "x", "secret")


def test_keycloak_identity_maps_roles() -> None:
    token = JwtVerifier.sign({"sub": "u1", "realm_access": {"roles": ["supervisor"]}}, "secret")
    principal = KeycloakIdentity(secret="secret").authenticate(token)
    assert principal.subject == "u1"
    assert "supervisor" in principal.roles


def test_ory_identity() -> None:
    token = JwtVerifier.sign({"sub": "u2", "roles": ["viewer"]}, "secret")
    principal = OryIdentity(secret="secret").authenticate(token)
    assert principal.roles == frozenset({"viewer"})


def test_build_identity_default() -> None:
    assert build_identity() is not None


def test_mock_authorizer() -> None:
    a = MockAuthorizer()
    assert a.check("u", "read", "r") is True
    assert a.check("u", "delete", "r") is False


def test_opa_real_http(opa_server: str) -> None:
    a = OPAAuthorizer(base_url=opa_server)
    assert a.check("u", "read", "r") is True
    assert a.check("u", "write", "r") is False
    assert build_authorizer() is not None


def test_step_up_store_ttl() -> None:
    store = StepUpStore(ttl_seconds=300)
    assert store.is_fresh("u") is False
    store.grant("u")
    assert store.is_fresh("u") is True
