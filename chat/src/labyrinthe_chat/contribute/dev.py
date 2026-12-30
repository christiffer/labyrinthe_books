"""The contribute mode's test mode (DEV_NO_AUTH=1), for running the server on
a developer's own computer (chat/README.md, Running a test version locally).

- No Google: /contribute/signin is a local form that signs in as any
  email-like name; the admin page takes any signed-in session, no GitHub.
- /contribute/mcp needs no OAuth: a request without a token acts as the dev
  account (DEV_ACCOUNT), which has a name and the current terms, and in-chat
  agreement is asked of any client.
- Without the filing App, `DryRunGitHub` stands in for it: each request is
  written to `<DATA_DIR>/filed/<n>.md` and served at
  /contribute/dev/filed/<n>, and nothing reaches GitHub.
- Every page carries a red banner saying so, and the MCP instructions say
  it is a test server.

It refuses to start unless PUBLIC_URL is on localhost, 127.0.0.1 or [::1]
and the server binds a loopback address. Never set it in chat/deploy/ (a
test checks the manifests).
"""

from __future__ import annotations

import asyncio
import ipaddress
import logging
import re
import secrets
from collections.abc import Callable
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from starlette.datastructures import MutableHeaders
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .github import Issue

log = logging.getLogger("labyrinthe_chat.contribute")

# The account the MCP endpoint acts as without a token, and the dev sign-in
# form's default: signing in as it on the web is the same account.
DEV_EMAIL = "dev@localhost"
DEV_NAME = "Test Contributor"
DEV_PROVIDER = "dev"

BANNER_DRY_RUN = "Test mode: no sign-in, nothing is sent to GitHub."
BANNER_FILING = "Test mode: no sign-in, but filing for real: requests go to GitHub."

INSTRUCTIONS = """\
This is a TEST server running on a developer's computer (DEV_NO_AUTH): there \
is no sign-in, every connection acts as one test account, and {filing}"""


def instructions(filing: bool) -> str:
    return INSTRUCTIONS.format(
        filing="requests are FILED FOR REAL on GitHub." if filing else "nothing is sent to GitHub: requests are written to local files."
    )


def is_loopback_host(host: str | None) -> bool:
    """Whether a host name or address is this computer only: localhost,
    127.0.0.0/8 or ::1 (with or without brackets)."""
    host = (host or "").strip().lower().rstrip(".")
    if host.startswith("[") and host.endswith("]"):
        host = host[1:-1]
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def is_loopback_url(url: str) -> bool:
    """Whether a URL is http(s) on a loopback host, any port."""
    try:
        u = urlsplit(url)
        host = u.hostname
    except ValueError:
        return False
    return u.scheme in ("http", "https") and is_loopback_host(host)


class DryRunGitHub:
    """Stands in for the filing App (github.GitHubApp) in test mode: each
    request is written to `<dir>/<n>.md`, numbered from 1, and its link is
    `<public_url>/contribute/dev/filed/<n>`."""

    SEPARATOR = "\n\n---- body ----\n\n"

    def __init__(self, directory: Path, public_url: str) -> None:
        self.dir = Path(directory)
        self.public_url = public_url.rstrip("/")
        self._lock = asyncio.Lock()

    def path(self, number: int) -> Path:
        return self.dir / f"{number}.md"

    def url(self, number: int) -> str:
        return f"{self.public_url}/contribute/dev/filed/{number}"

    def _numbers(self) -> list[int]:
        if not self.dir.is_dir():
            return []
        return sorted(int(p.stem) for p in self.dir.glob("*.md") if p.stem.isdigit())

    async def create_issue(self, title: str, body: str, labels: list[str]) -> Issue:
        async with self._lock:
            self.dir.mkdir(parents=True, exist_ok=True)
            number = (self._numbers() or [0])[-1] + 1
            path = self.path(number)
            path.write_text(f"# {title}\n\nLabels: {', '.join(labels)}{self.SEPARATOR}{body}\n", encoding="utf-8")
        log.warning("TEST MODE: not sent to GitHub; request %d written to %s", number, path)
        return Issue(number, self.url(number))

    def read(self, number: int) -> str | None:
        path = self.path(number)
        return path.read_text(encoding="utf-8") if path.is_file() else None

    async def find_issue(self, since: float, match: Callable[[str], bool]) -> Issue | None:
        for number in reversed(self._numbers()):
            text = self.read(number) or ""
            _, sep, body = text.partition(self.SEPARATOR)
            if sep and match(body.rstrip("\n")):
                return Issue(number, self.url(number))
        return None


def session_secret(data_dir: str) -> str:
    """The test mode's session secret, kept in the data folder so that a
    restart doesn't sign everyone out or spoil the forms of pages left open."""
    path = Path(data_dir) / "session-secret"
    try:
        secret = path.read_text(encoding="utf-8").strip()
        if len(secret) >= 32:
            return secret
    except FileNotFoundError:
        pass
    secret = secrets.token_urlsafe(48)
    path.write_text(secret, encoding="utf-8")
    path.chmod(0o600)
    return secret


class OneAddress:
    """Sends a browser that reached the test mode by another loopback name
    (http://127.0.0.1:8001, the address uvicorn logs) to PUBLIC_URL's: the
    forms only accept their own origin, and cookies belong to one name."""

    def __init__(self, app: ASGIApp, public_url: str) -> None:
        self.app = app
        url = urlsplit(public_url)
        self.base = f"{url.scheme}://{url.netloc}"
        self.netloc = url.netloc.lower()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        host = dict(scope.get("headers") or []).get(b"host", b"").decode("latin-1").lower()
        if not host or host == self.netloc or not scope["path"].startswith("/contribute"):
            await self.app(scope, receive, send)
            return
        target = self.base + scope.get("root_path", "") + scope["path"]
        if scope.get("query_string"):
            target += "?" + scope["query_string"].decode("latin-1")
        if scope["method"] in ("GET", "HEAD"):
            response: Response = RedirectResponse(target, status_code=302)
        else:
            response = HTMLResponse(
                f'<!doctype html><p>This test server is at <a href="{escape(self.base)}/contribute/account">'
                f"{escape(self.base)}</a>: open it there and try again.</p>",
                status_code=421,
            )
        await response(scope, receive, send)


class Banner:
    """Puts the test mode's banner at the top of every HTML page under
    /contribute/."""

    def __init__(self, app: ASGIApp, text: str) -> None:
        self.app = app
        self.html = f'<p class="test-mode" role="note">{text}</p>'.encode()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith("/contribute"):
            await self.app(scope, receive, send)
            return
        start: Message | None = None
        chunks: list[bytes] = []

        async def wrapped(message: Message) -> None:
            nonlocal start
            if message["type"] == "http.response.start":
                headers = MutableHeaders(raw=list(message.get("headers", [])))
                if headers.get("content-type", "").startswith("text/html"):
                    start = message
                    return
                await send(message)
                return
            if message["type"] == "http.response.body" and start is not None:
                chunks.append(message.get("body", b""))
                if message.get("more_body", False):
                    return
                body = re.sub(rb"<body([^>]*)>", lambda m: m.group(0) + self.html, b"".join(chunks), count=1)
                headers = MutableHeaders(raw=list(start.get("headers", [])))
                headers["content-length"] = str(len(body))
                await send({**start, "headers": headers.raw})
                await send({"type": "http.response.body", "body": body, "more_body": False})
                return
            await send(message)

        await self.app(scope, receive, wrapped)
