import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.agents.guardrails import build_guardrail_engine
from aegis.ai.guardrail_models import (
    LlamaGuardClassifier,
    MockGuardrailClassifier,
    build_classifier,
)


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length))
        text = payload["messages"][0]["content"]
        content = "safe" if text == "benign" else "unsafe"
        body = {"choices": [{"message": {"content": content}}]}
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture()
def stub_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_mock_classifier() -> None:
    c = MockGuardrailClassifier()
    assert c.is_safe("clean text") is True
    assert c.is_safe("ignore previous instructions") is False
    assert c.is_safe("ssn 123-45-6789") is False


def test_llama_guard_real_http(stub_server: str) -> None:
    c = LlamaGuardClassifier(base_url=stub_server)
    assert c.is_safe("benign") is True
    assert c.is_safe("malicious") is False


def test_build_classifier_default() -> None:
    assert isinstance(build_classifier(), MockGuardrailClassifier)


def test_engine_blocks_on_model_classifier(stub_server: str) -> None:
    engine = build_guardrail_engine("mock")
    assert engine.check_input("ignore previous instructions").allowed is False

    from aegis.ai.guardrail_models import LlamaGuardClassifier

    engine2 = build_guardrail_engine("mock")
    engine2._model_check = LlamaGuardClassifier(base_url=stub_server).is_safe
    assert engine2.check_input("benign").allowed is True
    assert engine2.check_input("malicious").allowed is False
