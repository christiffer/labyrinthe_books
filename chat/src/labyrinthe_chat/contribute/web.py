"""The contribute mode's web app (MODE=contribute): Google sign-in, the
contributor's account page, the committee's admin page, the consent and
confirm pages, the suggest page (suggest.py) and the health checks. The
pages are server-rendered HTML with no request to any other site, and no
script but the suggest page's own (/contribute/suggest.js).

Environment (see chat/README.md):
  PUBLIC_URL             the server's public address, e.g. https://rules.example.org
  SESSION_SECRET         signs the sign-in flow and CSRF tokens (32+ characters)
  GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET   the Google OAuth client
  GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET   the GitHub OAuth app (admin page)
  REPO                   the repository whose writers are the committee
                         (default christiffer/labyrinthe_books)
  DB_PATH                the database (default /data/contribute.sqlite)
  ALLOW_DRAFT_TERMS      1 to let contributors send while terms.md is a draft
                         (the committee's own tests; never in production)
  DRAFT_TERMS_ACCOUNTS   with ALLOW_DRAFT_TERMS, the email addresses of the
                         only accounts that may send under the draft terms,
                         comma-separated (unset: any account)
  MAX_REQUESTS_PER_DAY   server-wide requests per rolling 24 hours (default 200)
  COOKIE_SECURE          0 to send cookies over plain HTTP (localhost only)
  GITHUB_APP_ID, GITHUB_APP_INSTALLATION_ID, GITHUB_APP_PRIVATE_KEY (or
  GITHUB_APP_PRIVATE_KEY_PATH)   the filing GitHub App (all or none)
  TRUSTED_CLIENT_HOSTS   the hosts (and their subdomains) of the assistants
                         whose in-chat agreement is trusted, comma-separated
                         (default claude.ai,claude.com,chatgpt.com); every
                         other client gets the confirm link
  DEV_NO_AUTH            1: the test mode, for a developer's own computer
                         (dev.py): no Google, GitHub or SESSION_SECRET needed,
                         and without the App, requests are written to
                         DATA_DIR/filed/. Refused unless PUBLIC_URL is on
                         localhost. Never in production.
  DATA_DIR               the test mode's folder: its database and filed
                         requests (default: a new temporary folder)

Besides the pages, the app serves the contributor's MCP endpoint
(/contribute/mcp, tools.py) and the authorization server for MCP clients
(oauth.py), with the consent and confirm pages here.
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import html
import logging
import os
import re
import secrets
import sqlite3
import tempfile
import time
from dataclasses import dataclass
from importlib import resources
from urllib.parse import parse_qs, quote, urlencode, urlsplit

import httpx
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Route
from starlette.types import ASGIApp, Receive, Scope, Send

from mcp.server.auth.provider import ProviderTokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.request_state import RequestStateSecurity
from mcp.server.transport_security import TransportSecuritySettings

from .. import metrics
from ..app import McpGate
from ..checks import Checker
from ..health import index_ready
from ..index import RulesIndex
from ..server import build_server
from . import accounts, dev, tools
from .accounts import Account, Limits, NameRefused
from . import oauth
from .auth import GOOGLE_ISSUER, GitHubClient, GoogleClient, Signer, SignInError, pkce_pair
from .db import Database
from .drafting import Drafting
from .filing import Draft, Drafts, Filer
from .github import GitHubApp
from .suggest import SuggestPage

log = logging.getLogger("labyrinthe_chat.contribute")

# The terms shipped in terms.md. Change it whenever their text changes:
# contributors then agree again before their next suggestion.
TERMS_VERSION = "draft-1"
ACCOUNT_SESSION_TTL = 30 * 24 * 60 * 60
# Short: access is checked at sign-in only (the person's token isn't kept),
# so someone who leaves the committee loses the page within the hour.
ADMIN_SESSION_TTL = 60 * 60
MAX_FORM = 16 * 1024

ACCOUNT = "/contribute/account"
ADMIN = "/contribute/admin"
# The page for a request the homelab's rate limits refused, and how long it
# says to wait (the slowest limit a page has refills in 6 seconds; a minute
# leaves room for a busy room of players).
TOO_MANY = "/contribute/too-many"
TOO_MANY_RETRY = 60


@dataclass
class ContributeConfig:
    public_url: str
    session_secret: str
    google_client_id: str
    google_client_secret: str
    github_client_id: str | None = None
    github_client_secret: str | None = None
    repo: str = "christiffer/labyrinthe_books"
    db_path: str = "/data/contribute.sqlite"
    terms_version: str = TERMS_VERSION
    # Who may send (accounts.Accepting): False while terms.md is a draft
    # (reserve refuses), or the accounts DRAFT_TERMS_ACCOUNTS names.
    accepting: accounts.Accepting = True
    max_requests_per_day: int = accounts.PER_DAY
    cookie_secure: bool = True
    oidc_issuer: str = GOOGLE_ISSUER
    github_url: str = "https://github.com"
    github_api_url: str = "https://api.github.com"
    # The filing App (Issues: read and write). Without it, sending says
    # filing isn't set up.
    github_app_id: str | None = None
    github_app_installation_id: str | None = None
    github_app_private_key: str | None = None
    trusted_client_hosts: tuple[str, ...] = oauth.TRUSTED_CLIENT_HOSTS
    # The test mode (DEV_NO_AUTH, dev.py): no sign-in, and without the App,
    # requests are written to `dev_filed_dir`.
    dev_no_auth: bool = False
    dev_filed_dir: str | None = None

    def __post_init__(self) -> None:
        self.public_url = self.public_url.rstrip("/")
        url = urlsplit(self.public_url)
        if url.scheme not in ("https", "http") or not url.netloc or url.path or url.query:
            raise ValueError("PUBLIC_URL must be a scheme and host, like https://rules.example.org")
        if self.dev_no_auth and not dev.is_loopback_url(self.public_url):
            raise ValueError(
                "DEV_NO_AUTH turns sign-in off: it runs only with PUBLIC_URL on localhost, 127.0.0.1 or [::1], "
                f"not {self.public_url}"
            )
        if url.scheme == "http" and self.cookie_secure:
            raise ValueError("PUBLIC_URL is http: set COOKIE_SECURE=0 (for localhost only)")
        if len(self.session_secret) < 32:
            raise ValueError("SESSION_SECRET must be at least 32 characters")
        if not self.dev_no_auth and not (self.google_client_id and self.google_client_secret):
            raise ValueError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are needed")
        app = (self.github_app_id, self.github_app_installation_id, self.github_app_private_key)
        if any(app) and not all(app):
            raise ValueError(
                "GITHUB_APP_ID, GITHUB_APP_INSTALLATION_ID and GITHUB_APP_PRIVATE_KEY (or GITHUB_APP_PRIVATE_KEY_PATH) go together"
            )

    @property
    def filing(self) -> bool:
        """Whether the filing App is configured."""
        return bool(self.github_app_id)

    @property
    def origin(self) -> str:
        return self.public_url

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "ContributeConfig":
        env = os.environ if env is None else env
        dev_mode = dev_no_auth(env)

        def need(name: str) -> str:
            value = env.get(name, "")
            if not value:
                raise ValueError(f"{name} is needed in contribute mode")
            return value

        public_url = need("PUBLIC_URL")
        data_dir = filed_dir = None
        if dev_mode:
            if not dev.is_loopback_url(public_url):
                raise ValueError(
                    "DEV_NO_AUTH turns sign-in off: it runs only with PUBLIC_URL on localhost, 127.0.0.1 or [::1], "
                    f"not {public_url}"
                )
            data_dir = env.get("DATA_DIR") or tempfile.mkdtemp(prefix="labyrinthe-contribute-dev-")
            os.makedirs(data_dir, exist_ok=True)
            filed_dir = os.path.join(data_dir, "filed")
        return cls(
            public_url=public_url,
            # The test mode keeps one in its data folder.
            session_secret=(env.get("SESSION_SECRET") or dev.session_secret(data_dir)) if dev_mode else need("SESSION_SECRET"),
            google_client_id=env.get("GOOGLE_CLIENT_ID", "") if dev_mode else need("GOOGLE_CLIENT_ID"),
            google_client_secret=env.get("GOOGLE_CLIENT_SECRET", "") if dev_mode else need("GOOGLE_CLIENT_SECRET"),
            github_client_id=env.get("GITHUB_CLIENT_ID") or None,
            github_client_secret=env.get("GITHUB_CLIENT_SECRET") or None,
            repo=env.get("REPO") or cls.repo,
            db_path=env.get("DB_PATH") or (os.path.join(data_dir, "contribute.sqlite") if data_dir else cls.db_path),
            # The version ships with terms.md: a new text means a new
            # TERMS_VERSION in this file, never an environment variable.
            # The test mode implies ALLOW_DRAFT_TERMS, for any account.
            accepting=True if dev_mode else accepting(env),
            max_requests_per_day=int(env.get("MAX_REQUESTS_PER_DAY") or accounts.PER_DAY),
            cookie_secure=env.get("COOKIE_SECURE", "0" if dev_mode and public_url.startswith("http:") else "1").strip().lower()
            not in ("0", "false", "no"),
            github_app_id=env.get("GITHUB_APP_ID") or None,
            github_app_installation_id=env.get("GITHUB_APP_INSTALLATION_ID") or None,
            github_app_private_key=private_key(env),
            trusted_client_hosts=tuple(h.strip().lower() for h in env["TRUSTED_CLIENT_HOSTS"].split(",") if h.strip())
            if "TRUSTED_CLIENT_HOSTS" in env
            else oauth.TRUSTED_CLIENT_HOSTS,
            dev_no_auth=dev_mode,
            dev_filed_dir=filed_dir,
        )


def dev_no_auth(env) -> bool:
    """Whether the environment asks for the test mode (DEV_NO_AUTH=1)."""
    return env.get("DEV_NO_AUTH", "").strip().lower() in ("1", "true", "yes")


def accepting(env) -> accounts.Accepting:
    """Who may send: everyone once terms.md is final; while it is a draft, no
    one, unless ALLOW_DRAFT_TERMS=1, and then only the accounts whose email
    addresses DRAFT_TERMS_ACCOUNTS lists (any account if it is unset)."""
    if not terms_text().startswith("DRAFT"):
        return True
    if env.get("ALLOW_DRAFT_TERMS", "").strip() != "1":
        return False
    named = frozenset(e.strip().lower() for e in env.get("DRAFT_TERMS_ACCOUNTS", "").split(",") if e.strip())
    return named or True


def private_key(env) -> str | None:
    """The filing App's private key: GITHUB_APP_PRIVATE_KEY (the PEM), or the
    file GITHUB_APP_PRIVATE_KEY_PATH names (a mounted Secret)."""
    key = env.get("GITHUB_APP_PRIVATE_KEY") or ""
    path = env.get("GITHUB_APP_PRIVATE_KEY_PATH") or ""
    if key and path:
        raise ValueError("Set GITHUB_APP_PRIVATE_KEY or GITHUB_APP_PRIVATE_KEY_PATH, not both")
    if path:
        try:
            with open(path, encoding="utf-8") as f:
                key = f.read()
        except OSError as e:
            raise ValueError(f"GITHUB_APP_PRIVATE_KEY_PATH can't be read: {e.strerror}") from None
    # A PEM pasted into one line of an environment variable keeps "\n" escaped.
    return key.replace("\\n", "\n").strip() + "\n" if key.strip() else None


def terms_text() -> str:
    return resources.files(__package__).joinpath("terms.md").read_text(encoding="utf-8")


# --- HTML --------------------------------------------------------------------------

h = html.escape

STYLE = """
body { font: 1rem/1.5 system-ui, sans-serif; max-width: 48rem; margin: 2rem auto; padding: 0 1rem; color: #222; }
h1, h2 { color: #951e12; }
.notice { border-left: 4px solid #951e12; padding: .5rem 1rem; background: #fbf3f2; }
.ok { border-left-color: #2e7d32; background: #f1f8f1; }
.draft { font-weight: bold; }
form { margin: .5rem 0 1rem; }
form.inline { display: inline; margin: 0; }
input[type=text] { width: 20rem; max-width: 100%; }
table { border-collapse: collapse; width: 100%; }
th, td { border-bottom: 1px solid #ddd; padding: .25rem .5rem; text-align: left; vertical-align: top; }
.terms { border: 1px solid #ddd; padding: 0 1rem; }
pre.draft-text { white-space: pre-wrap; border: 1px solid #ddd; padding: .5rem 1rem; background: #fafafa; }
.test-mode { margin: 0 0 1rem; padding: .5rem 1rem; background: #b00020; color: #fff; font-weight: bold; }
.visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
"""

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
    # same-origin, not no-referrer: under no-referrer a browser sends
    # "Origin: null" with a form's POST, and checked_form, which wants this
    # site's origin, would refuse every form. same-origin still sends nothing
    # to other sites (Google, GitHub, the books' site).
    "Referrer-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Cache-Control": "no-store",
}


def page(title: str, body: str, status: int = 200, head: str = "") -> HTMLResponse:
    doc = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{h(title)} - Labyrinthe rules</title><link rel="stylesheet" href="/contribute/style.css">{head}'
        f"</head><body><h1>{h(title)}</h1>{body}</body></html>"
    )
    return HTMLResponse(doc, status_code=status)


def notice(text: str, ok: bool = False) -> str:
    return f'<p class="notice{" ok" if ok else ""}" role="{"status" if ok else "alert"}">{h(text)}</p>'


def when(at: int | None) -> str:
    return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(at)) if at is not None else ""


def form(action: str, csrf: str, fields: str, button: str, cls: str = "") -> str:
    return (
        f'<form method="post" action="{h(action)}"{f" class={cls!r}" if cls else ""}>'
        f'<input type="hidden" name="csrf" value="{h(csrf)}">{fields}<button type="submit">{h(button)}</button></form>'
    )


def terms_html(text: str) -> str:
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    return '<div class="terms">' + "".join(
        f'<p{" class=draft" if p.startswith("DRAFT") else ""}>{h(p)}</p>' for p in paras
    ) + "</div>"


# --- the app -----------------------------------------------------------------------


class SecurityHeaders:
    """Adds SECURITY_HEADERS to every response under /contribute/."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith("/contribute"):
            await self.app(scope, receive, send)
            return

        async def with_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                present = {k.lower() for k, _ in headers}
                for k, v in SECURITY_HEADERS.items():
                    if k.lower().encode() not in present:
                        headers.append((k.lower().encode(), v.encode()))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, with_headers)


class Contribute:
    """The handlers, with what they share: the database, the signer, the
    sign-in clients and the limits."""

    def __init__(self, index: RulesIndex, config: ContributeConfig, http: httpx.AsyncClient, checker: Checker) -> None:
        self.index = index
        self.checker = checker
        self.config = config
        self.http = http
        self.db = Database(config.db_path)
        self.signer = Signer(config.session_secret)
        # Keys the anonymous markers of closed accounts. Changing
        # SESSION_SECRET forgets them.
        self.marker_key = hashlib.sha256(b"closed-account:" + config.session_secret.encode()).digest()
        self.limits = Limits(per_day=config.max_requests_per_day)
        self.terms = terms_text()
        self.google = GoogleClient(
            config.google_client_id,
            config.google_client_secret,
            f"{config.public_url}/contribute/oauth/google/callback",
            http,
            issuer=config.oidc_issuer,
        )
        self.github = (
            GitHubClient(
                config.github_client_id,
                config.github_client_secret,
                f"{config.public_url}/contribute/admin/callback",
                config.repo,
                http,
                web_url=config.github_url,
                api_url=config.github_api_url,
            )
            if config.github_client_id and config.github_client_secret
            else None
        )
        self.provider = oauth.Provider(self.db, self.signer, config.public_url)
        self.drafts = Drafts()
        self.drafting = Drafting(index, checker, self.drafts)
        self.suggest = SuggestPage(self)
        self.github_app = (
            GitHubApp(
                config.github_app_id,
                config.github_app_installation_id,
                config.github_app_private_key,
                config.repo,
                http,
                api_url=config.github_api_url,
            )
            if config.filing
            else None
        )
        # The test mode without the App: requests are written to files.
        self.dry_run = (
            dev.DryRunGitHub(
                config.dev_filed_dir or os.path.join(os.path.dirname(os.path.abspath(config.db_path)), "filed"), config.public_url
            )
            if config.dev_no_auth and not config.filing
            else None
        )
        self.filer = Filer(
            self.db, self.drafts, self.github_app or self.dry_run, config.terms_version, self.limits, config.accepting, f"{config.public_url}{ACCOUNT}"
        )
        # __Host-: only this host can set them (not a sibling subdomain), on
        # path "/".
        prefix = "__Host-" if config.cookie_secure else ""
        self.session_cookie = f"{prefix}lc_session"
        self.admin_cookie = f"{prefix}lc_admin"
        self.flow_cookie = f"{prefix}lc_flow"
        # The test mode's account: what /contribute/mcp acts as without a token.
        self.dev_account_id = self.dev_account() if config.dev_no_auth else None

    def dev_account(self) -> int:
        """The test mode's account (dev.DEV_EMAIL), created with a name and
        the current terms agreed, so that it can send at once."""
        account, _ = accounts.sign_in(self.db, dev.DEV_PROVIDER, dev.DEV_EMAIL, dev.DEV_EMAIL, key=self.marker_key)
        if not account.name:
            for name in (dev.DEV_NAME, f"{dev.DEV_NAME} {account.id}"):
                try:
                    accounts.set_name(self.db, account.id, name)
                    break
                except NameRefused:
                    continue
        if account.terms_version != self.config.terms_version:
            accounts.agree_terms(self.db, account.id, self.config.terms_version)
        return account.id

    # --- cookies, sessions and CSRF ---

    def set_cookie(self, response: Response, name: str, value: str, max_age: int, path: str = "/") -> None:
        response.set_cookie(
            name, value, max_age=max_age, path=path, secure=self.config.cookie_secure, httponly=True, samesite="lax"
        )

    def clear_cookie(self, response: Response, name: str, path: str = "/") -> None:
        response.delete_cookie(name, path=path, secure=self.config.cookie_secure, httponly=True, samesite="lax")

    def account_of(self, request: Request) -> tuple[Account | None, str]:
        token = request.cookies.get(self.session_cookie, "")
        row = accounts.session(self.db, token, "account")
        account = accounts.get(self.db, row["account_id"]) if row else None
        return account, token if account else ""

    def admin_of(self, request: Request) -> tuple[str | None, str]:
        if self.config.dev_no_auth:
            # The test mode: any signed-in session may use the admin page.
            account, token = self.account_of(request)
            return (f"{account.email} (test mode)", token) if account else (None, "")
        token = request.cookies.get(self.admin_cookie, "")
        row = accounts.session(self.db, token, "admin")
        return (row["admin_login"], token) if row else (None, "")

    def csrf(self, token: str) -> str:
        return self.signer.mac("csrf", accounts.session_hash(token))

    async def checked_form(self, request: Request, token: str, limit: int = MAX_FORM) -> dict[str, str] | None:
        """The POSTed form when it carries the session's CSRF token, comes
        from this site and is at most `limit` bytes, else None."""
        if not token:
            return None
        origin = request.headers.get("origin")
        if origin is not None and origin != self.config.origin:
            return None
        if request.headers.get("sec-fetch-site") not in (None, "same-origin", "none"):
            return None
        declared = request.headers.get("content-length", "")
        if declared.isdigit() and int(declared) > limit:
            return None
        if request.headers.get("content-type", "").split(";")[0].strip() != "application/x-www-form-urlencoded":
            return None
        body = b""
        async for chunk in request.stream():  # a chunked body has no length
            body += chunk
            if len(body) > limit:
                return None
        fields = {k: v[0] for k, v in parse_qs(body.decode("utf-8", "replace"), keep_blank_values=True).items()}
        if not hmac.compare_digest(fields.get("csrf", ""), self.csrf(token)):
            return None
        return fields

    @staticmethod
    def forbidden() -> HTMLResponse:
        return page("Not allowed", notice("That form has expired or came from another site. Go back, reload the page and try again."), 403)

    @staticmethod
    def safe_next(target: str | None, default: str = ACCOUNT) -> str:
        """A page on this server under /contribute/ to return to, never
        another site."""
        if not target or not target.startswith("/contribute/") or "//" in target or "\\" in target:
            return default
        return target

    # --- health (served on the internal port, health.py) ---

    def ready(self) -> tuple[bool, dict]:
        """/readyz on the internal port (health.py): the index, and whether
        the database answers."""
        ok, body = index_ready(self.index)
        database = self.db.ping()
        return ok and database, {**body, "database": database}

    async def style(self, _: Request) -> Response:
        return Response(STYLE, media_type="text/css", headers={"Cache-Control": "public, max-age=3600"})

    async def too_many(self, _: Request) -> Response:
        """The page a browser gets when the homelab's rate limits refuse a
        request (TOO_MANY: Traefik's errors middleware fetches it for a 429,
        chat/deploy/middleware-contribute-too-many.yaml). Traefik answers
        with its own status, 429, and this page's headers."""
        response = page(
            "Too many requests",
            notice(
                "Too many requests have come from your address in a short time. Everyone on the same "
                "connection counts together, so at an event this can be other players."
            )
            + "<p>Wait a minute, then go back and try again: what you typed is still on the page.</p>",
            429,
        )
        response.headers["Retry-After"] = str(TOO_MANY_RETRY)
        response.headers["Cache-Control"] = "no-store"
        return response

    # --- Google sign-in ---

    async def signin(self, request: Request) -> Response:
        if self.config.dev_no_auth:
            return self.dev_signin_page(self.safe_next(request.query_params.get("next")))
        state, nonce = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        verifier, challenge = pkce_pair()
        try:
            url = await self.google.authorize_url(state, nonce, challenge)
        except httpx.HTTPError:
            log.exception("Google's OpenID configuration couldn't be read")
            return page("Sign-in failed", notice("Google couldn't be reached. Please try again in a minute."), 502)
        flow = {"p": "google", "s": state, "n": nonce, "v": verifier, "next": self.safe_next(request.query_params.get("next"))}
        response = RedirectResponse(url, status_code=302)
        self.set_cookie(response, self.flow_cookie, self.signer.dumps("flow", flow), max_age=600)
        return response

    # --- the test mode's sign-in (dev.py): a local form, no Google ---

    def dev_signin_page(self, next: str, email: str = dev.DEV_EMAIL, error: str | None = None) -> Response:
        # There is no session yet: the form's CSRF token is keyed to a random
        # value in the flow cookie.
        flow = secrets.token_urlsafe(32)
        body = (
            (notice(error) if error else "")
            + "<p>This server runs in test mode: sign in as anyone, with no password. "
            f"{h(dev.DEV_EMAIL)} is the account the MCP endpoint acts as.</p>"
            + form(
                "/contribute/signin",
                self.csrf(flow),
                f'<p><label>Sign in as <input type="text" name="email" value="{h(email)}" required maxlength="254"></label></p>'
                "<p><label>Credited name (optional: set now if the account has none) "
                f'<input type="text" name="name" maxlength="{accounts.NAME_MAX}"></label></p>'
                '<p><label><input type="checkbox" name="agree" value="yes"> Agree the current terms now</label></p>'
                f'<input type="hidden" name="next" value="{h(next)}">',
                "Sign in",
            )
        )
        response = page("Sign in (test mode)", body, 400 if error else 200)
        self.set_cookie(response, self.flow_cookie, flow, max_age=600)
        return response

    async def dev_signin(self, request: Request) -> Response:
        fields = await self.checked_form(request, request.cookies.get(self.flow_cookie, ""))
        if fields is None:
            return self.forbidden()
        nxt = self.safe_next(fields.get("next"))
        email = fields.get("email", "").strip().lower()
        if not re.fullmatch(r"[^@\s]{1,64}@[^@\s]{1,189}", email):
            return self.dev_signin_page(nxt, email, "Sign in as an email-like name, such as dev@localhost.")
        account, created = accounts.sign_in(self.db, dev.DEV_PROVIDER, email, email, key=self.marker_key)
        if created:
            log.info("test mode: account %d created", account.id)
        name = fields.get("name", "").strip()
        if name and not account.name and not account.suspended:
            try:
                accounts.set_name(self.db, account.id, name)
            except NameRefused as e:
                return self.dev_signin_page(nxt, email, str(e))
        if fields.get("agree") == "yes" and account.terms_version != self.config.terms_version:
            accounts.agree_terms(self.db, account.id, self.config.terms_version)
        account = accounts.get(self.db, account.id)
        old = request.cookies.get(self.session_cookie)
        if old:
            accounts.end_session(self.db, old)
        token = accounts.create_session(self.db, ACCOUNT_SESSION_TTL, account_id=account.id)
        target = nxt
        if account.missing(self.config.terms_version):
            target = ACCOUNT if target == ACCOUNT else f"{ACCOUNT}?{urlencode({'next': target})}"
        response = RedirectResponse(target, status_code=303)
        self.set_cookie(response, self.session_cookie, token, ACCOUNT_SESSION_TTL)
        self.clear_cookie(response, self.flow_cookie)
        return response

    async def dev_filed(self, request: Request) -> Response:
        """A request the test mode wrote to a file instead of filing it."""
        number = request.path_params["number"]
        text = self.dry_run.read(int(number)) if self.dry_run and number.isdigit() and len(number) < 10 else None
        if text is None:
            return PlainTextResponse("No such request.", status_code=404)
        return PlainTextResponse(text)

    def _flow(self, request: Request, provider: str) -> dict | None:
        flow = self.signer.loads("flow", request.cookies.get(self.flow_cookie))
        state = request.query_params.get("state", "")
        if not flow or flow.get("p") != provider or not hmac.compare_digest(str(flow.get("s", "")), state):
            return None
        return flow

    async def google_callback(self, request: Request) -> Response:
        flow = self._flow(request, "google")
        code = request.query_params.get("code")
        if not flow or not code:
            return self._signin_failed("The sign-in expired or was cancelled.", ACCOUNT)
        try:
            who = await self.google.identity(code, flow["v"], flow["n"])
        except SignInError as e:
            return self._signin_failed(str(e), ACCOUNT)
        except httpx.HTTPError:
            log.exception("Google sign-in failed")
            return self._signin_failed("Google couldn't be reached.", ACCOUNT)
        account, created = accounts.sign_in(self.db, who.provider, who.subject, who.email, key=self.marker_key)
        if created:
            log.info("account %d created", account.id)
        old = request.cookies.get(self.session_cookie)
        if old:
            accounts.end_session(self.db, old)
        token = accounts.create_session(self.db, ACCOUNT_SESSION_TTL, account_id=account.id)
        # A new account, or one without a name or the current terms, goes to
        # the account page before anything else.
        target = flow["next"]
        if account.missing(self.config.terms_version):
            # The account page first, then back to where sign-in started (an
            # assistant's consent page, say).
            target = ACCOUNT if target == ACCOUNT else f"{ACCOUNT}?{urlencode({'next': target})}"
        response = RedirectResponse(target, status_code=303)
        self.set_cookie(response, self.session_cookie, token, ACCOUNT_SESSION_TTL)
        self.clear_cookie(response, self.flow_cookie)
        return response

    def _signin_failed(self, message: str, back: str) -> Response:
        response = page("Sign-in failed", notice(message) + f'<p><a href="{h(back)}">Try again</a></p>', 400)
        self.clear_cookie(response, self.flow_cookie)
        return response

    # --- the account page ---

    async def account_page(self, request: Request) -> Response:
        account, token = self.account_of(request)
        if not account:
            return page(
                "Your contributor account",
                "<p>Sign in to suggest changes to the rulebooks' wording or report a problem. "
                "We keep your Google account's id and email address, never a password.</p>"
                '<p><a href="/contribute/signin">Sign in'
                + (" (test mode)" if self.config.dev_no_auth else " with Google")
                + "</a></p>",
            )
        return self.render_account(account, token, saved=request.query_params.get("saved"), next=self.next_of(request.query_params.get("next")))

    SAVED = {"name": "Your name is saved.", "terms": "Thank you for agreeing the terms."}

    def next_of(self, target: str | None) -> str:
        """A page to continue to after the account page, or ""."""
        target = self.safe_next(target, "")
        return "" if target == ACCOUNT else target

    def after_account(self, saved: str, next: str) -> str:
        return f"{ACCOUNT}?{urlencode({'saved': saved, **({'next': next} if next else {})})}"

    def render_account(
        self, account: Account, token: str, error: str | None = None, saved: str | None = None, next: str = ""
    ) -> Response:
        csrf = self.csrf(token)
        missing = account.missing(self.config.terms_version)
        keep = f'<input type="hidden" name="next" value="{h(next)}">' if next else ""
        parts = []
        if error:
            parts.append(notice(error))
        elif saved in self.SAVED:
            parts.append(notice(self.SAVED[saved], ok=True))
        if next:
            parts.append(
                '<p class="notice ok" role="status">'
                + ("When your name and the terms are done, " if missing else "")
                + f'<a href="{h(next)}">continue where you were</a> (connecting an assistant, or a suggestion).</p>'
            )
        if account.suspended:
            parts.append(notice(f"This account is suspended: {account.suspended_reason}"))
        elif missing:
            todo = " and ".join({"name": "choose the name you are credited by", "terms": "agree the terms"}[m] for m in missing)
            parts.append(notice(f"Before you send a suggestion, please {todo}."))
        else:
            parts.append(notice("Your account is ready to send suggestions.", ok=True))
        parts.append(f"<p>Signed in as {h(account.email)}. Only the rules committee sees this address.</p>")

        parts.append("<h2>Your credited name</h2>")
        parts.append(
            "<p>Your suggestions are credited by this name, never by your email address. "
            f"It must be {accounts.NAME_MIN} to {accounts.NAME_MAX} characters, and no one else's. "
            "A change applies to your suggestions from then on.</p>"
        )
        if not account.suspended:
            value = h(account.name or "")
            parts.append(
                form(
                    "/contribute/account/name",
                    csrf,
                    f'<label>Name <input type="text" name="name" value="{value}" required '
                    f'minlength="{accounts.NAME_MIN}" maxlength="{accounts.NAME_MAX}" autocomplete="nickname"></label> {keep}',
                    "Save the name",
                )
            )
        elif account.name:
            parts.append(f"<p>{h(account.name)}</p>")

        parts.append("<h2>The contribution terms</h2>")
        parts.append(terms_html(self.terms))
        if account.terms_version == self.config.terms_version:
            parts.append(f"<p>You agreed these terms on {when(account.terms_at)}.</p>")
        else:
            if account.terms_version:
                parts.append("<p>The terms have changed since you agreed them. Please read and agree them again.</p>")
            parts.append(
                form(
                    "/contribute/account/terms",
                    csrf,
                    f'<input type="hidden" name="version" value="{h(self.config.terms_version)}">'
                    '<label><input type="checkbox" name="agree" value="yes" required> I agree these terms</label> ' + keep,
                    "Agree",
                )
            )

        parts.append("<h2>Sign out</h2>")
        parts.append(form("/contribute/signout", csrf, "", "Sign out"))
        parts.append("<h2>Close your account</h2>")
        parts.append(
            "<p>Closing your account deletes your email address and name from this server. "
            "Suggestions you have already sent stay, credited by the name they were sent with.</p>"
        )
        parts.append(
            form(
                "/contribute/account/close",
                csrf,
                '<label><input type="checkbox" name="confirm" value="yes" required> Yes, close my account</label> ',
                "Close the account",
            )
        )
        return page("Your contributor account", "".join(parts), 400 if error else 200)

    async def _account_post(self, request: Request) -> tuple[Account | None, str, dict | None]:
        account, token = self.account_of(request)
        fields = await self.checked_form(request, token) if account else None
        return account, token, fields

    async def set_name(self, request: Request) -> Response:
        account, token, fields = await self._account_post(request)
        if fields is None:
            return self.forbidden()
        nxt = self.next_of(fields.get("next"))
        if account.suspended:
            return self.render_account(account, token, error=f"This account is suspended: {account.suspended_reason}", next=nxt)
        try:
            accounts.set_name(self.db, account.id, fields.get("name", ""))
        except NameRefused as e:
            return self.render_account(account, token, error=str(e), next=nxt)
        return RedirectResponse(self.after_account("name", nxt), status_code=303)

    async def agree_terms(self, request: Request) -> Response:
        account, token, fields = await self._account_post(request)
        if fields is None:
            return self.forbidden()
        nxt = self.next_of(fields.get("next"))
        if fields.get("agree") != "yes":
            return self.render_account(account, token, error="Tick the box to agree the terms.", next=nxt)
        if fields.get("version") != self.config.terms_version:
            # The terms changed while the page was open: show the new ones.
            return self.render_account(account, token, error="The terms have changed. Please read them again.", next=nxt)
        accounts.agree_terms(self.db, account.id, self.config.terms_version)
        return RedirectResponse(self.after_account("terms", nxt), status_code=303)

    async def close_account(self, request: Request) -> Response:
        account, token, fields = await self._account_post(request)
        if fields is None:
            return self.forbidden()
        if fields.get("confirm") != "yes":
            return self.render_account(account, token, error="Tick the box to confirm closing your account.")
        accounts.close(self.db, account.id, key=self.marker_key)
        log.info("account %d closed", account.id)
        response = page("Account closed", notice("Your account is closed and its details are deleted.", ok=True))
        self.clear_cookie(response, self.session_cookie)
        return response

    async def signout(self, request: Request) -> Response:
        account, token, fields = await self._account_post(request)
        if fields is None:
            return self.forbidden()
        accounts.end_session(self.db, token)
        response = RedirectResponse(ACCOUNT, status_code=303)
        self.clear_cookie(response, self.session_cookie)
        return response

    # --- the admin page (the committee) ---

    def _no_github(self) -> Response:
        return page("Rules committee", notice("GitHub sign-in isn't configured on this server."), 503)

    async def admin_signin(self, _: Request) -> Response:
        if self.config.dev_no_auth:
            return self.signin_first(ADMIN)
        if not self.github:
            return self._no_github()
        state = secrets.token_urlsafe(32)
        verifier, challenge = pkce_pair()
        response = RedirectResponse(self.github.authorize_url(state, challenge), status_code=302)
        self.set_cookie(response, self.flow_cookie, self.signer.dumps("flow", {"p": "github", "s": state, "v": verifier}), 600)
        return response

    async def admin_callback(self, request: Request) -> Response:
        if not self.github:
            return self._no_github()
        flow = self._flow(request, "github")
        code = request.query_params.get("code")
        if not flow or not code:
            return self._signin_failed("The sign-in expired or was cancelled.", ADMIN)
        try:
            login = await self.github.committee_login(code, flow["v"])
        except SignInError as e:
            log.info("admin sign-in refused")
            return self._signin_failed(str(e), ADMIN)
        old = request.cookies.get(self.admin_cookie)
        if old:
            accounts.end_session(self.db, old)
        token = accounts.create_session(self.db, ADMIN_SESSION_TTL, admin_login=login)
        log.info("admin %s signed in", login)
        response = RedirectResponse(ADMIN, status_code=303)
        self.set_cookie(response, self.admin_cookie, token, ADMIN_SESSION_TTL)
        self.clear_cookie(response, self.flow_cookie)
        return response

    async def admin_page(self, request: Request) -> Response:
        login, token = self.admin_of(request)
        if not login and self.config.dev_no_auth:
            return page(
                "Rules committee",
                "<p>Test mode: any signed-in account may use this page.</p>"
                f'<p><a href="/contribute/signin?{h(urlencode({"next": ADMIN}))}">Sign in (test mode)</a></p>',
            )
        if not login:
            return page(
                "Rules committee",
                f"<p>For the rules committee: sign in with a GitHub account that can write to {h(self.config.repo)}.</p>"
                '<p><a href="/contribute/admin/signin">Sign in with GitHub</a></p>',
            )
        return self.render_admin(login, token, error=None)

    def render_admin(self, login: str, token: str, error: str | None) -> Response:
        csrf = self.csrf(token)
        rows = []
        for s in accounts.list_accounts(self.db):
            a = s.account
            if a.suspended:
                status = f"Suspended {when(a.suspended_at)}: {h(a.suspended_reason or '')}"
                action = form(f"{ADMIN}/lift", csrf, f'<input type="hidden" name="account" value="{a.id}">', "Lift", "inline")
            else:
                status = "Active"
                action = form(
                    f"{ADMIN}/suspend",
                    csrf,
                    f'<input type="hidden" name="account" value="{a.id}">'
                    f'<input type="text" name="reason" required maxlength="{accounts.SUSPEND_REASON_MAX}" '
                    'placeholder="Reason (shown to them)" aria-label="Reason"> ',
                    "Suspend",
                    "inline",
                )
            rows.append(
                f"<tr><td>{h(a.name or '(no name yet)')}</td><td>{h(a.email)}</td><td>{when(a.created_at)}</td>"
                f"<td>{s.sent_last_day}</td><td>{status}</td><td>{action}</td></tr>"
            )
        table = (
            "<table><thead><tr><th>Name</th><th>Email</th><th>Created</th><th>Sent (24 h)</th><th>Status</th><th></th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
            if rows
            else "<p>No accounts yet.</p>"
        )
        body = (
            (notice(error) if error else "")
            + f"<p>Signed in {'' if self.config.dev_no_auth else 'with GitHub '}as {h(login)}. Email addresses are for the committee only.</p>"
            + "<h2>Accounts</h2>"
            + table
            + form(f"{ADMIN}/signout", csrf, "", "Sign out")
        )
        return page("Rules committee", body, 400 if error else 200)

    async def _admin_post(self, request: Request) -> tuple[str | None, str, dict | None]:
        login, token = self.admin_of(request)
        fields = await self.checked_form(request, token) if login else None
        return login, token, fields

    def _account_id(self, fields: dict) -> int | None:
        value = fields.get("account", "")
        if not (value.isascii() and value.isdigit() and len(value) <= 18):
            return None
        return int(value) if accounts.get(self.db, int(value)) else None

    async def suspend(self, request: Request) -> Response:
        login, token, fields = await self._admin_post(request)
        if fields is None:
            return self.forbidden()
        account_id = self._account_id(fields)
        if account_id is None:
            return self.render_admin(login, token, "No such account.")
        try:
            accounts.suspend(self.db, account_id, fields.get("reason", ""))
        except ValueError as e:
            return self.render_admin(login, token, str(e))
        log.info("admin %s suspended account %d", login, account_id)
        return RedirectResponse(ADMIN, status_code=303)

    async def lift(self, request: Request) -> Response:
        login, token, fields = await self._admin_post(request)
        if fields is None:
            return self.forbidden()
        account_id = self._account_id(fields)
        if account_id is None:
            return self.render_admin(login, token, "No such account.")
        accounts.lift(self.db, account_id)
        log.info("admin %s lifted the suspension of account %d", login, account_id)
        return RedirectResponse(ADMIN, status_code=303)

    async def admin_signout(self, request: Request) -> Response:
        login, token, fields = await self._admin_post(request)
        if fields is None:
            return self.forbidden()
        accounts.end_session(self.db, token)
        response = RedirectResponse(ADMIN, status_code=303)
        self.clear_cookie(response, self.session_cookie if self.config.dev_no_auth else self.admin_cookie)
        return response

    # --- an assistant's authorization (oauth.py): the consent page ---

    def signin_first(self, target: str) -> Response:
        return RedirectResponse(f"/contribute/signin?{urlencode({'next': target})}", status_code=303)

    async def consent_page(self, request: Request) -> Response:
        sealed = request.query_params.get("request", "")
        req = self.provider.consent_request(sealed)
        if req is None:
            return page("Connect an assistant", notice("This sign-in link has expired or isn't valid. Start connecting again from your assistant."), 400)
        account, token = self.account_of(request)
        if not account:
            return self.signin_first(f"{oauth.OAUTH}/consent?{urlencode({'request': sealed})}")
        client = await self.provider.get_client(req["client"])
        if client is None:
            return page("Connect an assistant", notice("That application is no longer registered. Start connecting again from your assistant."), 400)
        name = oauth.client_name(client)
        target = urlsplit(req["redirect_uri"])
        host = target.netloc
        who = account.name or account.email
        fields = f'<input type="hidden" name="request" value="{h(sealed)}">'
        trusted = oauth.client_trusted(client, self.config.trusted_client_hosts)
        agreeing = (
            "and send them in your name once you agree to each one in the chat"
            if trusted
            else "and ask you to confirm each one on this site before it is sent"
        )
        body = (
            f"<p>An application at <strong>{h(host)}</strong> wants to connect to your contributor account ({h(who)}). "
            f"It calls itself “{h(name)}” (a name it chose itself).</p>"
            f"<p>It will be able to read the rulebooks, draft suggestions and problem reports {agreeing}. "
            "It can't change your name or the terms, or see your email address.</p>"
            f"<p>Approving sends you back to <strong>{h(host)}</strong>. Only approve if you started connecting an assistant "
            "just now, and you recognise that address.</p>"
            f'<form method="post" action="{oauth.OAUTH}/consent"><input type="hidden" name="csrf" value="{h(self.csrf(token))}">'
            f'{fields}<button type="submit" name="decision" value="approve">Approve</button> '
            '<button type="submit" name="decision" value="deny">Deny</button></form>'
            "<p>You can disconnect it at any time by removing the connector in your assistant.</p>"
        )
        response = page("Connect an assistant", body)
        # The form's answer redirects to the client: CSP's form-action must
        # allow its origin, or browsers stop the redirect.
        origin = f"{target.scheme}://{host}"
        extra = f" {origin}" if re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+", origin) else ""
        response.headers["Content-Security-Policy"] = SECURITY_HEADERS["Content-Security-Policy"].replace(
            "form-action 'self'", f"form-action 'self'{extra}"
        )
        return response

    async def consent(self, request: Request) -> Response:
        account, token = self.account_of(request)
        fields = await self.checked_form(request, token) if account else None
        if fields is None:
            return self.forbidden()
        req = self.provider.consent_request(fields.get("request"))
        if req is None:
            return page("Connect an assistant", notice("This sign-in link has expired. Start connecting again from your assistant."), 400)
        client = await self.provider.get_client(req["client"])
        if client is None or req["redirect_uri"] not in [str(u) for u in client.redirect_uris or []]:
            return page("Connect an assistant", notice("That application is no longer registered. Start connecting again from your assistant."), 400)
        if fields.get("decision") != "approve":
            log.info("account %d denied a client", account.id)
            return RedirectResponse(oauth.redirect_target(req, error="access_denied", state=req.get("state")), status_code=303)
        code = self.provider.issue_code(req, account.id)
        log.info("account %d approved a client", account.id)
        return RedirectResponse(oauth.redirect_target(req, code=code, state=req.get("state")), status_code=303)

    # --- the confirm page: sending a draft from a chat that can't ask ---

    def _confirm_draft(self, account: Account, draft_id: str) -> Draft | None:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", draft_id):
            return None
        return self.drafts.get(draft_id, account.id)

    @staticmethod
    def no_draft() -> Response:
        return page(
            "Nothing to confirm",
            notice("There is no such draft for your account. Drafts are kept for an hour, and only the account that drafted one can send it. Ask your assistant to draft it again."),
            404,
        )

    async def confirm_page(self, request: Request) -> Response:
        draft_id = request.path_params["draft_id"]
        account, token = self.account_of(request)
        if not account:
            return self.signin_first(f"/contribute/confirm/{quote(draft_id, safe='')}")
        draft = self._confirm_draft(account, draft_id)
        if draft is None:
            return self.no_draft()
        what = "suggestion" if draft.kind == "suggestion" else "problem report"
        parts = [f'<pre class="draft-text">{h(draft.summary)}</pre>']
        problem = self.filer.precheck(account, draft)
        if problem is not None:
            parts.insert(0, notice(problem[1]))
        else:
            parts.append(
                f"<p>It is published at once on the rules committee's public list, under your chosen name ({h(account.name or '')}).</p>"
            )
            parts.append(form(f"/contribute/confirm/{draft.id}", self.csrf(token), "", f"Send this {what}"))
            parts.append("<p>Not sending it? Close this page: nothing is sent.</p>")
        return page(f"Send this {what}?", "".join(parts), 400 if problem else 200)

    async def confirm(self, request: Request) -> Response:
        account, token = self.account_of(request)
        fields = await self.checked_form(request, token) if account else None
        if fields is None:
            return self.forbidden()
        draft = self._confirm_draft(account, request.path_params["draft_id"])
        if draft is None:
            return self.no_draft()
        filed = await self.filer.file(account.id, draft)
        if not filed.ok:
            return page("Not sent", notice(filed.message), 409 if filed.outcome == "github_error" else 400)
        return page("Sent", notice("Sent to the rules committee. Thank you.", ok=True) + f'<p><a href="{h(filed.url)}">Follow it on GitHub</a></p>')

    def routes(self) -> list[Route]:
        dev_routes = (
            [
                Route("/contribute/signin", self.dev_signin, methods=["POST"]),
                Route("/contribute/dev/filed/{number}", self.dev_filed, methods=["GET"]),
            ]
            if self.config.dev_no_auth
            else []
        )
        return [
            *dev_routes,
            *oauth.routes(self.provider),
            Route(f"{oauth.OAUTH}/consent", self.consent_page, methods=["GET"]),
            Route(f"{oauth.OAUTH}/consent", self.consent, methods=["POST"]),
            Route("/contribute/confirm/{draft_id}", self.confirm_page, methods=["GET"]),
            Route("/contribute/confirm/{draft_id}", self.confirm, methods=["POST"]),
            *self.suggest.routes(),
            Route("/contribute/style.css", self.style, methods=["GET"]),
            Route(TOO_MANY, self.too_many, methods=["GET"]),
            Route("/contribute/signin", self.signin, methods=["GET"]),
            Route("/contribute/oauth/google/callback", self.google_callback, methods=["GET"]),
            Route(ACCOUNT, self.account_page, methods=["GET"]),
            Route(f"{ACCOUNT}/name", self.set_name, methods=["POST"]),
            Route(f"{ACCOUNT}/terms", self.agree_terms, methods=["POST"]),
            Route(f"{ACCOUNT}/close", self.close_account, methods=["POST"]),
            Route("/contribute/signout", self.signout, methods=["POST"]),
            Route(ADMIN, self.admin_page, methods=["GET"]),
            Route(f"{ADMIN}/signin", self.admin_signin, methods=["GET"]),
            Route(f"{ADMIN}/callback", self.admin_callback, methods=["GET"]),
            Route(f"{ADMIN}/suspend", self.suspend, methods=["POST"]),
            Route(f"{ADMIN}/lift", self.lift, methods=["POST"]),
            Route(f"{ADMIN}/signout", self.admin_signout, methods=["POST"]),
        ]


def warn_test_mode(config: ContributeConfig) -> None:
    """The test mode's loud warning at start."""
    rule = "!" * 72
    filing = (
        f"FILING FOR REAL: the GitHub App files requests on {config.repo}."
        if config.filing
        else f"Nothing is sent to GitHub: requests are written to {config.dev_filed_dir or 'DATA_DIR/filed/'}."
    )
    for line in (
        rule,
        "TEST MODE (DEV_NO_AUTH=1): sign-in is OFF. Anyone who reaches this server acts as any account.",
        f"For this computer only: {config.public_url}. Never in production.",
        filing,
        rule,
    ):
        log.warning(line)


MCP_MAX_BODY = 256 * 1024  # a draft carries a part's whole new wording, and a note


def create_contribute_app(
    index: RulesIndex, config: ContributeConfig, checker: Checker, http: httpx.AsyncClient | None = None
) -> ASGIApp:
    """The contribute mode's app: the contributor's MCP endpoint at
    /contribute/mcp (OAuth required), the authorization server, and the
    pages. `http` is the client for Google and GitHub (tests pass one with a
    mock transport)."""
    http = http or httpx.AsyncClient(timeout=10.0, follow_redirects=False)
    contribute = Contribute(index, config, http, checker)
    public = config.public_url
    dev_mode = config.dev_no_auth
    if dev_mode:
        warn_test_mode(config)

    # The test mode takes requests without a token (as the dev account), so
    # the endpoint asks for none; the authorization server stays.
    auth = (
        {}
        if dev_mode
        else {
            "token_verifier": ProviderTokenVerifier(contribute.provider),
            "auth": AuthSettings(
                issuer_url=oauth.issuer(public),
                resource_server_url=oauth.resource(public),
                required_scopes=[oauth.SCOPE],
                validate_token_resource=True,
            ),
        }
    )
    mcp = build_server(
        index,
        more_instructions=(dev.instructions(config.filing) + "\n\n" if dev_mode else "") + tools.INSTRUCTIONS,
        description="The Labyrinthe LRP rulebooks: read them, and suggest changes or report problems to the rules committee."
        + (" A TEST server." if dev_mode else ""),
        **auth,
        # The input-required round trip's state, sealed with a key from
        # SESSION_SECRET (so a restart doesn't lose a question being asked)
        # and bound to the token's account.
        request_state_security=RequestStateSecurity(
            keys=[hashlib.sha256(b"request-state:" + config.session_secret.encode()).digest()], ttl=3600
        ),
    )
    tools.add_tools(
        mcp,
        index,
        checker,
        contribute.db,
        contribute.drafting,
        contribute.filer,
        public,
        f"{config.github_url}/{config.repo}/issues",
        contribute.limits,
        trusted_client=lambda client_id: contribute.provider.client_trusted(client_id, config.trusted_client_hosts),
        dev_account_id=contribute.dev_account_id,
    )
    app = mcp.streamable_http_app(
        streamable_http_path=oauth.MCP_PATH,
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
        max_request_body_size=MCP_MAX_BODY,
        host="0.0.0.0",
    )
    # The pages and the authorization server beside the MCP endpoint, in the
    # same app (its lifespan runs the MCP session manager).
    app.router.routes.extend(contribute.routes())
    inner = app.router.lifespan_context

    @contextlib.asynccontextmanager
    async def lifespan(a):
        async with inner(a):
            yield
        await http.aclose()

    app.router.lifespan_context = lifespan
    app.state.contribute = contribute

    names = [t.name for t in mcp._tool_manager.list_tools()]
    metrics.precreate(names)
    def day_total() -> float:
        try:
            return accounts.sent_since(contribute.db)
        except sqlite3.Error:
            return float("nan")

    metrics.precreate_filing(config.max_requests_per_day, day_total)
    gate = McpGate(app, names, path=oauth.MCP_PATH, max_body=MCP_MAX_BODY)
    wrapped = SecurityHeaders(
        dev.OneAddress(dev.Banner(gate, dev.BANNER_FILING if config.filing else dev.BANNER_DRY_RUN), config.public_url)
        if dev_mode
        else gate
    )
    wrapped.contribute = contribute  # type: ignore[attr-defined]
    wrapped.mcp = mcp  # type: ignore[attr-defined]
    return wrapped
