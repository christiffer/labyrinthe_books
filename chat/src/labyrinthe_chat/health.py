"""The internal port (METRICS_PORT, default 9090): the health checks and the
Prometheus metrics, kept off the app's port so that nothing the ingress
routes to can reach them. The kubelet probes and Prometheus scrape this port
from inside the cluster; the public address serves neither.

`ready` returns (ready, body): /readyz answers 200 with the body when ready,
503 otherwise; /healthz answers "ok" while the process serves at all; any
other path is the metrics.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from prometheus_client import make_wsgi_app

Ready = Callable[[], tuple[bool, dict]]


def internal_app(ready: Ready):
    metrics = make_wsgi_app()

    def app(environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path == "/healthz":
            start_response("200 OK", [("Content-Type", "text/plain")])
            return [b"ok"]
        if path == "/readyz":
            ok, body = ready()
            start_response("200 OK" if ok else "503 Service Unavailable", [("Content-Type", "application/json")])
            return [json.dumps(body).encode()]
        return metrics(environ, start_response)

    return app


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _Quiet(WSGIRequestHandler):
    def log_message(self, *args) -> None:  # no access log (fair_use 3)
        pass


def serve_internal(port: int, ready: Ready) -> WSGIServer:
    server = make_server("0.0.0.0", port, internal_app(ready), server_class=_Server, handler_class=_Quiet)
    threading.Thread(target=server.serve_forever, daemon=True, name="internal-port").start()
    return server


def index_ready(index) -> tuple[bool, dict]:
    """Reading's readiness: an index with no entries or no edition is not one
    to serve."""
    m = index.manifest
    body = {"edition": m.get("edition"), "commit": m.get("commit"), "entries": len(index.entries)}
    return bool(index.entries) and bool(m.get("edition")), body
