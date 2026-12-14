"""The web app: the MCP endpoint at /mcp, health checks, and Prometheus
metrics on a port of their own.

Environment:
  INDEX_DIR      the rules index (default /srv/index)
  PORT           the app's port (default 8000)
  METRICS_PORT   the metrics port (default 9090; 0 for none)
  ALLOWED_HOSTS  comma-separated Host headers to accept (default: any). The
                 server is public, so DNS-rebinding protection only matters
                 when it runs on a developer's machine.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from prometheus_client import start_http_server
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse

from . import metrics
from .index import RulesIndex
from .server import build_server

log = logging.getLogger("labyrinthe_chat")


def create_app(index: RulesIndex, allowed_hosts: list[str] | None = None):
    mcp = build_server(index)

    @mcp.custom_route("/healthz", methods=["GET"], include_in_schema=False)
    async def healthz(_: Request):
        return PlainTextResponse("ok")

    @mcp.custom_route("/readyz", methods=["GET"], include_in_schema=False)
    async def readyz(_: Request):
        # The index is loaded before the app starts, so ready means serving it.
        m = index.manifest
        return JSONResponse(
            {"edition": m.get("edition"), "commit": m.get("commit"), "entries": len(index.entries)}
        )

    security = (
        TransportSecuritySettings(enable_dns_rebinding_protection=True, allowed_hosts=allowed_hosts)
        if allowed_hosts
        else TransportSecuritySettings(enable_dns_rebinding_protection=False)
    )
    metrics.set_index(index.edition, index.manifest.get("commit", ""), len(index.entries))
    return mcp.streamable_http_app(
        stateless_http=True,
        json_response=True,
        transport_security=security,
        host="0.0.0.0",
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    index_dir = Path(os.environ.get("INDEX_DIR", "/srv/index"))
    index = RulesIndex.load(index_dir)
    log.info("loaded %d entries, edition %s", len(index.entries), index.edition)
    metrics_port = int(os.environ.get("METRICS_PORT", "9090"))
    if metrics_port:
        start_http_server(metrics_port)
    hosts = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h.strip()]
    app = create_app(index, hosts or None)
    # No access log: it would record clients' addresses (fair_use 3).
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), access_log=False, proxy_headers=True)


if __name__ == "__main__":
    main()
