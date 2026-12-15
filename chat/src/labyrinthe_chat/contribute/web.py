"""The contribute mode's web app (MODE=contribute): Google sign-in, the
contributor's account page, the committee's admin page, and the health
checks. The pages are server-rendered HTML, with no script and no request to
any other site.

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
  MAX_REQUESTS_PER_DAY   server-wide requests per rolling 24 hours (default 200)
  COOKIE_SECURE          0 to send cookies over plain HTTP (localhost only)
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import html
import logging
import os
import secrets
import time
from dataclasses import dataclass
from importlib import resources
from urllib.parse import parse_qs, urlsplit

import httpx
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Route
from starlette.types import ASGIApp, Receive, Scope, Send

from ..index import RulesIndex
from . import accounts
from .accounts import Account, Limits, NameRefused
from .auth import GOOGLE_ISSUER, GitHubClient, GoogleClient, Signer, SignInError, pkce_pair
from .db import Database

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
    accepting: bool = True  # False while terms.md is a draft (reserve refuses)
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

    def __post_init__(self) -> None:
        self.public_url = self.public_url.rstrip("/")
        url = urlsplit(self.public_url)
        if url.scheme not in ("https", "http") or not url.netloc or url.path or url.query:
            raise ValueError("PUBLIC_URL must be a scheme and host, like https://rules.example.org")
        if url.scheme == "http" and self.cookie_secure:
            raise ValueError("PUBLIC_URL is http: set COOKIE_SECURE=0 (for localhost only)")
        if len(self.session_secret) < 32:
            raise ValueError("SESSION_SECRET must be at least 32 characters")
        if not (self.google_client_id and self.google_client_secret):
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

        def need(name: str) -> str:
            value = env.get(name, "")
            if not value:
                raise ValueError(f"{name} is needed in contribute mode")
            return value

        return cls(
            public_url=need("PUBLIC_URL"),
            session_secret=need("SESSION_SECRET"),
            google_client_id=need("GOOGLE_CLIENT_ID"),
            google_client_secret=need("GOOGLE_CLIENT_SECRET"),
            github_client_id=env.get("GITHUB_CLIENT_ID") or None,
            github_client_secret=env.get("GITHUB_CLIENT_SECRET") or None,
            repo=env.get("REPO") or cls.repo,
            db_path=env.get("DB_PATH") or cls.db_path,
            # The version ships with terms.md: a new text means a new
            # TERMS_VERSION in this file, never an environment variable.
            accepting=not terms_text().startswith("DRAFT")
            or env.get("ALLOW_DRAFT_TERMS", "").strip() == "1",
            max_requests_per_day=int(env.get("MAX_REQUESTS_PER_DAY") or accounts.PER_DAY),
            cookie_secure=env.get("COOKIE_SECURE", "1").strip().lower() not in ("0", "false", "no"),
            github_app_id=env.get("GITHUB_APP_ID") or None,
            github_app_installation_id=env.get("GITHUB_APP_INSTALLATION_ID") or None,
            github_app_private_key=private_key(env),
        )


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
"""

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Cache-Control": "no-store",
}


def page(title: str, body: str, status: int = 200) -> HTMLResponse:
    doc = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{h(title)} - Labyrinthe rules</title><link rel="stylesheet" href="/contribute/style.css">'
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

    def __init__(self, index: RulesIndex, config: ContributeConfig, http: httpx.AsyncClient) -> None:
        self.index = index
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
        # __Host-: only this host can set them (not a sibling subdomain), on
        # path "/".
        prefix = "__Host-" if config.cookie_secure else ""
        self.session_cookie = f"{prefix}lc_session"
        self.admin_cookie = f"{prefix}lc_admin"
        self.flow_cookie = f"{prefix}lc_flow"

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
        token = request.cookies.get(self.admin_cookie, "")
        row = accounts.session(self.db, token, "admin")
        return (row["admin_login"], token) if row else (None, "")

    def csrf(self, token: str) -> str:
        return self.signer.mac("csrf", accounts.session_hash(token))

    async def checked_form(self, request: Request, token: str) -> dict[str, str] | None:
        """The POSTed form when it carries the session's CSRF token and comes
        from this site, else None."""
        if not token:
            return None
        origin = request.headers.get("origin")
        if origin is not None and origin != self.config.origin:
            return None
        if request.headers.get("sec-fetch-site") not in (None, "same-origin", "none"):
            return None
        declared = request.headers.get("content-length", "")
        if declared.isdigit() and int(declared) > MAX_FORM:
            return None
        if request.headers.get("content-type", "").split(";")[0].strip() != "application/x-www-form-urlencoded":
            return None
        body = b""
        async for chunk in request.stream():  # a chunked body has no length
            body += chunk
            if len(body) > MAX_FORM:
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

    # --- health ---

    async def healthz(self, _: Request) -> Response:
        return PlainTextResponse("ok")

    async def readyz(self, _: Request) -> Response:
        m = self.index.manifest
        database = self.db.ping()
        body = {"edition": m.get("edition"), "commit": m.get("commit"), "entries": len(self.index.entries), "database": database}
        ready = database and bool(self.index.entries) and bool(m.get("edition"))
        return JSONResponse(body, status_code=200 if ready else 503)

    async def style(self, _: Request) -> Response:
        return Response(STYLE, media_type="text/css", headers={"Cache-Control": "public, max-age=3600"})

    # --- Google sign-in ---

    async def signin(self, request: Request) -> Response:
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
        target = ACCOUNT if account.missing(self.config.terms_version) else flow["next"]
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
                '<p><a href="/contribute/signin">Sign in with Google</a></p>',
            )
        return self.render_account(account, token, saved=request.query_params.get("saved"))

    SAVED = {"name": "Your name is saved.", "terms": "Thank you for agreeing the terms."}

    def render_account(self, account: Account, token: str, error: str | None = None, saved: str | None = None) -> Response:
        csrf = self.csrf(token)
        missing = account.missing(self.config.terms_version)
        parts = []
        if error:
            parts.append(notice(error))
        elif saved in self.SAVED:
            parts.append(notice(self.SAVED[saved], ok=True))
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
                    f'minlength="{accounts.NAME_MIN}" maxlength="{accounts.NAME_MAX}" autocomplete="nickname"></label> ',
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
                    '<label><input type="checkbox" name="agree" value="yes" required> I agree these terms</label> ',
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
        if account.suspended:
            return self.render_account(account, token, error=f"This account is suspended: {account.suspended_reason}")
        try:
            accounts.set_name(self.db, account.id, fields.get("name", ""))
        except NameRefused as e:
            return self.render_account(account, token, error=str(e))
        return RedirectResponse(f"{ACCOUNT}?saved=name", status_code=303)

    async def agree_terms(self, request: Request) -> Response:
        account, token, fields = await self._account_post(request)
        if fields is None:
            return self.forbidden()
        if fields.get("agree") != "yes":
            return self.render_account(account, token, error="Tick the box to agree the terms.")
        if fields.get("version") != self.config.terms_version:
            # The terms changed while the page was open: show the new ones.
            return self.render_account(account, token, error="The terms have changed. Please read them again.")
        accounts.agree_terms(self.db, account.id, self.config.terms_version)
        return RedirectResponse(f"{ACCOUNT}?saved=terms", status_code=303)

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
            + f"<p>Signed in with GitHub as {h(login)}. Email addresses are for the committee only.</p>"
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
        self.clear_cookie(response, self.admin_cookie)
        return response

    def routes(self) -> list[Route]:
        return [
            Route("/healthz", self.healthz, methods=["GET"]),
            Route("/readyz", self.readyz, methods=["GET"]),
            Route("/contribute/style.css", self.style, methods=["GET"]),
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


def create_contribute_app(index: RulesIndex, config: ContributeConfig, http: httpx.AsyncClient | None = None) -> ASGIApp:
    """The contribute mode's app. `http` is the client for Google and GitHub
    (tests pass one with a mock transport)."""
    http = http or httpx.AsyncClient(timeout=10.0, follow_redirects=False)
    contribute = Contribute(index, config, http)

    @contextlib.asynccontextmanager
    async def lifespan(_app):
        yield
        await http.aclose()

    app = Starlette(routes=contribute.routes(), lifespan=lifespan)
    app.state.contribute = contribute
    wrapped = SecurityHeaders(app)
    wrapped.contribute = contribute  # type: ignore[attr-defined]
    return wrapped
