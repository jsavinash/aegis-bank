import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.ai.integrations import EnvSecretStore, VaultSecretStore


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        body = {"data": {"data": {"password": "s3cr3t"}}}
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture()
def vault_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_vault_real_http(vault_server: str) -> None:
    store = VaultSecretStore(addr=vault_server, token="t")
    assert store.get("password") == "s3cr3t"


def test_vault_missing_key_raises(vault_server: str) -> None:
    with pytest.raises(KeyError):
        VaultSecretStore(addr=vault_server).get("missing")


def test_vault_unreachable_raises() -> None:
    with pytest.raises(RuntimeError):
        VaultSecretStore(addr="http://127.0.0.1:1").get("x")


def test_env_store_default() -> None:
    assert EnvSecretStore(env={"K": "v"}).get("K") == "v"
