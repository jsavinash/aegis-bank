import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.ai.inference import (
    VLLMLLM,
    LiteLLMLLM,
    MockLLM,
    OllamaLLM,
    RouterLLM,
    complete_json,
)


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(length)
        if self.path.endswith("/api/generate"):
            body = {"response": "hello"}
        elif self.path.endswith("/v1/completions"):
            body = {"choices": [{"text": "world"}]}
        else:
            body = {"choices": [{"message": {"content": "hi"}}]}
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
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_ollama_real_http(stub_server: str) -> None:
    assert OllamaLLM(base_url=stub_server).complete("x") == "hello"


def test_vllm_real_http(stub_server: str) -> None:
    assert VLLMLLM(base_url=stub_server).complete("x") == "world"


def test_litellm_real_http(stub_server: str) -> None:
    assert LiteLLMLLM(base_url=stub_server).complete("x") == "hi"


def test_complete_json_mock() -> None:
    assert complete_json(MockLLM(), "x") == {"ok": True, "schema": "object"}


def test_router_for_step() -> None:
    fast, slow = MockLLM(prefix="fast"), MockLLM(prefix="slow")
    router = RouterLLM(backends={"reason": slow}, default=fast)
    assert router.for_step("reason") is slow
    assert router.for_step("extract") is fast


def test_unreachable_raises() -> None:
    with pytest.raises(RuntimeError):
        OllamaLLM(base_url="http://127.0.0.1:1").complete("x")


def test_budget_blocks_runaway_cost() -> None:
    from aegis.ai.budget import BudgetExceeded, TokenBudget

    budget = TokenBudget(limit=5)
    router = RouterLLM(backends={}, default=MockLLM(), budget=budget)
    with pytest.raises(BudgetExceeded):
        router.complete("x" * 100)
    assert budget.remaining() == 0
