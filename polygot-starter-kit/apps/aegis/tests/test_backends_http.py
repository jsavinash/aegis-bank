import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from aegis.agents.state import EvidenceItem
from aegis.ai.backends import Neo4jGraph, QdrantVectorStore


class _Handler(BaseHTTPRequestHandler):
    def _send(self, body: dict) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_PUT(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(length)
        self._send({"result": {"status": "ok"}})

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length))
        if self.path.endswith("/points/search"):
            return self._send(
                {
                    "result": [
                        {"payload": {"ref": "r1", "source": "s", "kind": "k", "snippet": "mule"}}
                    ]
                }
            )
        statements = payload.get("statements", [])
        statement = statements[0]["statement"] if statements else ""
        if statement.startswith("MATCH"):
            return self._send({"results": [{"data": [{"row": ["b"]}]}]})
        return self._send({"results": []})

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture()
def stub_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_qdrant_real_http(stub_server: str) -> None:
    store = QdrantVectorStore(base_url=stub_server, collection="c")
    store.upsert(EvidenceItem(source="s", kind="k", ref="r1", snippet="mule network"))
    results = store.search("mule", k=1)
    assert results[0].ref == "r1"


def test_neo4j_real_http(stub_server: str) -> None:
    graph = Neo4jGraph(base_url=stub_server)
    graph.add_edge("a", "b")
    assert graph.neighbourhood("a", as_of="2026-01-01") == ["b"]


def test_backends_unreachable_raise() -> None:
    with pytest.raises(RuntimeError):
        QdrantVectorStore(base_url="http://127.0.0.1:1").search("x")
    with pytest.raises(RuntimeError):
        Neo4jGraph(base_url="http://127.0.0.1:1").neighbourhood("x")
