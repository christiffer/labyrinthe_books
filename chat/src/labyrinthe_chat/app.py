"""The web app: the MCP endpoint at /mcp; the health checks and Prometheus
metrics are on an internal port of their own (health.py), never the app's.

Environment:
  INDEX_DIR                the rules index (default /srv/index)
  PORT                     the app's port (default 8000)
  HOST                     the address it listens on (default 0.0.0.0; in
                           contribute mode's test mode, DEV_NO_AUTH, 127.0.0.1
                           and only a loopback address)
  METRICS_PORT             the internal port: health checks and metrics
                           (default 9090; 0 for none)
  ALLOWED_HOSTS            comma-separated Host headers /mcp accepts (default:
                           any). A name matches with any port or none
                           ("localhost" matches "localhost:8000"); "name:port"
                           matches that port only, "name:*" any port.
  ALLOWED_ORIGINS          comma-separated Origin headers /mcp accepts
                           (default: any). "https://claude.ai", or
                           "http://localhost:*" for any port.
  MAX_CONCURRENT_REQUESTS  requests to /mcp served at once (default 32); past
                           it, a request is refused at once with a 503 and
                           Retry-After: 1.
  MODE                     "read" (default): the public MCP endpoint above;
                           "contribute": contributors' accounts and sign-in
                           (contribute/web.py lists its environment).

The server is public and read-only, so by default it checks neither Host nor
Origin: behind Cloudflare and Traefik the Host is the public name, and on a
developer's machine 127.0.0.1 or localhost. DNS-rebinding protection only
matters for a server on a private network: set ALLOWED_HOSTS there.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from . import metrics
from .health import index_ready, serve_internal
from .index import RulesIndex
from .server import CALL_OUTCOME, CallOutcome, build_server

log = logging.getLogger("labyrinthe_chat")

MCP_PATH = "/mcp"
DEFAULT_MAX_CONCURRENT = 32
# The largest request body /mcp reads. A tool call's arguments are a few
# hundred bytes at most (the longest, a query, is capped at 500 characters).
MAX_BODY = 64 * 1024


def _split_host(host: str) -> tuple[str, str]:
    """A Host header (or pattern) as (name, port): "[::1]:8000" is ("[::1]", "8000")."""
    host = host.strip().lower()
    if host.startswith("["):
        end = host.find("]") + 1
        return host[:end], host[end + 1 :] if host[end : end + 1] == ":" else ""
    name, sep, port = host.partition(":")
    return (name, port) if sep and ":" not in port else (host, "")


def _host_allowed(host: str, patterns: list[str]) -> bool:
    """Whether a Host header matches one of ALLOWED_HOSTS: "*", a name (with
    any port or none), "name:*" (any port) or "name:port"."""
    name, port = _split_host(host)
    for p in patterns:
        p_name, p_port = _split_host(p)
        if p == "*" or (p_name == name and (p_port in ("", port) or (p_port == "*" and port))):
            return True
    return False


def _origin_allowed(origin: str, patterns: list[str]) -> bool:
    for p in patterns:
        if p == "*" or p == origin:
            return True
        if p.endswith(":*") and origin.startswith(p[:-1]) and origin[len(p) - 1 :].isdigit():
            return True
    return False


class McpGate:
    """ASGI middleware in front of /mcp:

    - Host and Origin checks (ALLOWED_HOSTS, ALLOWED_ORIGINS);
    - 405 for GET: in stateless mode the server offers no SSE stream, and the
      SDK would otherwise hold one open for ever;
    - a cap on requests in flight (MAX_CONCURRENT_REQUESTS): past it, a 503
      with Retry-After: 1 at once, rather than a queue without bound;
    - the tool-call metrics, measured from each request's arrival, for every
      tools/call, the ones the SDK refuses before the tool runs included.
    """

    def __init__(
        self,
        app: ASGIApp,
        tools: list[str],
        max_concurrent: int = DEFAULT_MAX_CONCURRENT,
        allowed_hosts: list[str] | None = None,
        allowed_origins: list[str] | None = None,
        path: str = MCP_PATH,
        max_body: int = MAX_BODY,
    ) -> None:
        self.app = app
        self.path = path
        self.max_body = max_body
        self.tools = set(tools)
        self.max_concurrent = max_concurrent
        self.allowed_hosts = allowed_hosts or []
        self.allowed_origins = allowed_origins or []
        self.in_flight = 0

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"].rstrip("/") != self.path:
            await self.app(scope, receive, send)
            return
        start = time.perf_counter()
        headers = Headers(scope=scope)
        if self.allowed_hosts and not _host_allowed(headers.get("host", ""), self.allowed_hosts):
            await Response("Invalid Host header", status_code=421)(scope, receive, send)
            return
        origin = headers.get("origin")
        if origin and self.allowed_origins and not _origin_allowed(origin, self.allowed_origins):
            await Response("Invalid Origin header", status_code=403)(scope, receive, send)
            return
        if scope["method"] == "GET":
            await Response(status_code=405, headers={"Allow": "POST"})(scope, receive, send)
            return
        if scope["method"] != "POST":
            await self.app(scope, receive, send)
            return

        declared = headers.get("content-length", "")
        body = None if declared.isdigit() and int(declared) > self.max_body else await _read_body(receive, self.max_body)
        if body is None:
            await Response("Request body too large", status_code=413)(scope, receive, send)
            return
        tool = self._tool_of(body)

        if self.in_flight >= self.max_concurrent:
            metrics.REQUESTS_OVERLOADED.inc()
            if tool is not None:
                metrics.record(tool, "overloaded", time.perf_counter() - start)
            await Response("Too many requests in flight; retry in a second.", status_code=503, headers={"Retry-After": "1"})(
                scope, receive, send
            )
            return

        sent = False

        async def replay() -> Message:
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        status = 500

        async def send_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        holder = CallOutcome()
        token = CALL_OUTCOME.set(holder)
        self.in_flight += 1
        metrics.IN_FLIGHT.inc()
        try:
            await self.app(scope, replay, send_status)
        except BaseException:
            holder.outcome = holder.outcome or "server_error"
            raise
        finally:
            self.in_flight -= 1
            metrics.IN_FLIGHT.dec()
            CALL_OUTCOME.reset(token)
            if tool is not None:
                outcome = holder.outcome
                if outcome is None:
                    # The SDK answered before calling the tool: a malformed
                    # request or arguments it couldn't parse, or a failure.
                    outcome = "server_error" if status >= 500 else "invalid_args"
                metrics.record(tool, outcome, time.perf_counter() - start)

    def _tool_of(self, body: bytes) -> str | None:
        """The tool a tools/call request names (or metrics.UNKNOWN_TOOL), or
        None for any other request."""
        try:
            msg = json.loads(body)
        except ValueError:
            return None
        if not isinstance(msg, dict) or msg.get("method") != "tools/call":
            return None
        params = msg.get("params")
        name = params.get("name") if isinstance(params, dict) else None
        return name if isinstance(name, str) and name in self.tools else metrics.UNKNOWN_TOOL


async def _read_body(receive: Receive, limit: int) -> bytes | None:
    """The request's body, or None when it is longer than `limit`."""
    chunks = bytearray()
    while True:
        message = await receive()
        if message["type"] != "http.request":
            return bytes(chunks)
        chunks.extend(message.get("body", b""))
        if len(chunks) > limit:
            return None
        if not message.get("more_body", False):
            return bytes(chunks)


def create_app(
    index: RulesIndex,
    allowed_hosts: list[str] | None = None,
    allowed_origins: list[str] | None = None,
    max_concurrent: int = DEFAULT_MAX_CONCURRENT,
):
    mcp = build_server(index)

    tools = [t.name for t in mcp._tool_manager.list_tools()]
    metrics.precreate(tools)
    metrics.set_index(index.edition, index.manifest.get("commit", ""), len(index.entries))
    app = mcp.streamable_http_app(
        stateless_http=True,
        json_response=True,
        # McpGate checks Host and Origin, with port patterns and an "any" default.
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
        max_request_body_size=MAX_BODY,
        host="0.0.0.0",
    )
    return McpGate(app, tools, max_concurrent, allowed_hosts, allowed_origins)


def _list(name: str) -> list[str] | None:
    items = [h.strip() for h in os.environ.get(name, "").split(",") if h.strip()]
    return items or None


def bind_host(env, dev_no_auth: bool) -> str:
    """The address to listen on: HOST, or 0.0.0.0. The contribute mode's
    test mode (DEV_NO_AUTH) listens on 127.0.0.1 by default, and refuses any
    address but a loopback one."""
    host = (env.get("HOST") or "").strip() or ("127.0.0.1" if dev_no_auth else "0.0.0.0")
    if dev_no_auth:
        from .contribute.dev import is_loopback_host

        if not is_loopback_host(host):
            raise SystemExit(f"DEV_NO_AUTH turns sign-in off: it listens on a loopback address only (HOST=127.0.0.1), not {host}")
    return host


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    index_dir = Path(os.environ.get("INDEX_DIR", "/srv/index"))
    index = RulesIndex.load(index_dir)
    log.info("loaded %d entries, edition %s", len(index.entries), index.edition)
    mode = os.environ.get("MODE", "read").strip() or "read"
    if mode not in ("read", "contribute"):
        raise SystemExit(f"MODE must be read or contribute, not {mode!r}")
    if mode == "contribute":
        # Imported only here: the reading side loads none of it.
        from .contribute.web import ContributeConfig, create_contribute_app

        try:
            config = ContributeConfig.from_env()
        except ValueError as e:
            raise SystemExit(str(e)) from None
        from .checks import Checker

        app = create_contribute_app(index, config, Checker.load(index_dir))
        ready = app.contribute.ready  # type: ignore[attr-defined]
        metrics.set_index(index.edition, index.manifest.get("commit", ""), len(index.entries))
    else:
        ready = lambda: index_ready(index)  # noqa: E731
    host = bind_host(os.environ, config.dev_no_auth if mode == "contribute" else False)
    metrics_port = int(os.environ.get("METRICS_PORT", "9090"))
    if metrics_port:
        serve_internal(metrics_port, ready)
    if mode == "read":
        app = create_app(
            index,
            _list("ALLOWED_HOSTS"),
            _list("ALLOWED_ORIGINS"),
            int(os.environ.get("MAX_CONCURRENT_REQUESTS", str(DEFAULT_MAX_CONCURRENT))),
        )
    # No access log: it would record clients' addresses (fair_use 3).
    uvicorn.run(app, host=host, port=int(os.environ.get("PORT", "8000")), access_log=False, proxy_headers=True)


if __name__ == "__main__":
    main()
