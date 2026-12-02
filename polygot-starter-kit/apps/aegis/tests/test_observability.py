import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.ai.observability import InMemoryTracer, LangfuseTracer, OTelTracer, build_tracer


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(length)
        data = b"{}"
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


def test_in_memory_tracer() -> None:
    t = InMemoryTracer()
    with t.span("s"):
        t.log("e")
    assert t.spans == ["s"] and t.events == ["e"]
    assert build_tracer() is not None


def test_langfuse_real_http(stub_server: str) -> None:
    t = LangfuseTracer(public_key="p", secret_key="s", base_url=stub_server)
    with t.span("span-1"):
        pass
    t.log("event-1")


def test_otel_real_http(stub_server: str) -> None:
    t = OTelTracer(endpoint=stub_server)
    with t.span("span-2"):
        pass
    t.log("event-2")


def test_unreachable_raises() -> None:
    t = LangfuseTracer(base_url="http://127.0.0.1:1")
    with pytest.raises(RuntimeError), t.span("x"):
        pass
    with pytest.raises(RuntimeError):
        OTelTracer(endpoint="http://127.0.0.1:1").log("e")
