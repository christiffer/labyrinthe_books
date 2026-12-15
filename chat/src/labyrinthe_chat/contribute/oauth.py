"""The authorization server for MCP clients (docs/architecture/contributing.md,
Sign-in): OAuth 2.1 with dynamic client registration, PKCE and Google as the
upstream login, so that an assistant connects to /contribute/mcp in a
contributor's name.

- The issuer is `<PUBLIC_URL>/contribute` and every endpoint is under
  `/contribute/oauth/` (authorize, consent, token, register, revoke), so the
  Ingress's path split sends them all to this mode. The MCP SDK's handlers
  are mounted there explicitly: its `create_auth_routes` puts them at the
  root. The metadata is at the URL RFC 8414 derives from the issuer,
  `/.well-known/oauth-authorization-server/contribute`, and the protected
  resource's (RFC 9728) at `/.well-known/oauth-protected-resource/contribute/mcp`.
- Every authorization shows a consent page (web.py), even to a signed-in
  contributor: it names the client and the host it returns to, and the
  contributor approves with a form.
- A registered redirect URI is `https`, or `http` on a loopback address. A
  code is bound to its client, redirect URI, PKCE challenge and account, lasts
  five minutes and is used once (a second use revokes what the first gave).
- Access tokens last an hour and refresh tokens 30 days, both bound to the
  resource `<PUBLIC_URL>/contribute/mcp` (RFC 8707). A refresh rotates both.
- Client secrets, codes and tokens are stored as SHA-256 hashes only.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import ipaddress
import json
import secrets
import time
from typing import Any
from urllib.parse import unquote, urlsplit

from mcp.server.auth.handlers.authorize import AuthorizationHandler
from mcp.server.auth.handlers.metadata import MetadataHandler
from mcp.server.auth.handlers.register import RegistrationHandler
from mcp.server.auth.handlers.revoke import RevocationHandler
from mcp.server.auth.handlers.token import TokenHandler
from mcp.server.auth.middleware.client_auth import AuthenticationError, ClientAuthenticator
from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    AuthorizeError,
    RefreshToken,
    RegistrationError,
    TokenError,
    construct_redirect_uri,
)
from mcp.server.auth.settings import ClientRegistrationOptions
from mcp.server.transport_security import DEFAULT_MAX_REQUEST_BODY_SIZE, RequestBodyLimitMiddleware
from mcp.shared.auth import OAuthClientInformationFull, OAuthMetadata, OAuthToken
from mcp.shared.inbound import MCP_PROTOCOL_VERSION_HEADER
from pydantic import AnyHttpUrl, AnyUrl
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.routing import Route, request_response

from .auth import Signer
from .db import Database

SCOPE = "contribute"
CODE_TTL = 5 * 60
ACCESS_TTL = 60 * 60
REFRESH_TTL = 30 * 24 * 60 * 60
CONSENT_TTL = 10 * 60
# A client nobody has used for this long, with no live token, is forgotten.
CLIENT_IDLE = 24 * 60 * 60
MAX_REDIRECT_URIS = 10
MAX_CLIENT_NAME = 80

OAUTH = "/contribute/oauth"
MCP_PATH = "/contribute/mcp"


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _now() -> int:
    return int(time.time())


def issuer(public_url: str) -> str:
    return f"{public_url}/contribute"


def resource(public_url: str) -> str:
    return f"{public_url}{MCP_PATH}"


def same_resource(a: str | None, b: str) -> bool:
    """Whether a resource indicator names this server's MCP endpoint (a
    trailing slash and the scheme's and host's case aside)."""
    if not a:
        return False
    try:
        x, y = urlsplit(a), urlsplit(b)
    except ValueError:
        return False
    return (
        x.scheme.lower() == y.scheme.lower()
        and x.netloc.lower() == y.netloc.lower()
        and x.path.rstrip("/") == y.path.rstrip("/")
        and not x.query
        and not x.fragment
    )


def redirect_uri_allowed(uri: str) -> bool:
    """A redirect URI a client may register: https, or http on a loopback
    address (a desktop client's local listener); never a fragment or
    credentials in it."""
    try:
        u = urlsplit(uri)
        host = u.hostname
    except ValueError:
        return False
    if not host or u.fragment or u.username or u.password:
        return False
    if u.scheme == "https":
        return True
    if u.scheme != "http":
        return False
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def client_name(client: OAuthClientInformationFull) -> str:
    """The name a client registered (untrusted: shown escaped, cut short, on
    one line), or "An unnamed application"."""
    name = " ".join("".join(ch for ch in (client.client_name or "") if ch.isprintable()).split())
    if not name:
        return "An unnamed application"
    return name if len(name) <= MAX_CLIENT_NAME else name[: MAX_CLIENT_NAME - 1] + "…"


class Provider:
    """The SDK's OAuthAuthorizationServerProvider, on the contribute database.

    `authorize` doesn't sign anyone in: it seals the validated request into
    the consent page's URL. The consent page (web.py) signs the contributor in
    with Google if need be, asks them, and calls `issue_code`.
    """

    def __init__(self, db: Database, signer: Signer, public_url: str) -> None:
        self.db = db
        self.signer = signer
        self.public_url = public_url
        self.issuer = issuer(public_url)
        self.resource = resource(public_url)

    # -- clients

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        row = self.db.one("SELECT * FROM oauth_clients WHERE client_id = ?", (client_id,))
        if row is None:
            return None
        info = OAuthClientInformationFull.model_validate(json.loads(row["metadata"]))
        # Only the secret's hash is kept: ClientSecretAuthenticator compares
        # hashes. It stands in the secret's place so that a client registered
        # for a secret is never taken for a public one.
        info.client_secret = row["secret_hash"]
        return info

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        uris = [str(u) for u in client_info.redirect_uris or []]
        if not uris or len(uris) > MAX_REDIRECT_URIS:
            raise RegistrationError("invalid_redirect_uri", f"Register 1 to {MAX_REDIRECT_URIS} redirect URIs.")
        bad = [u for u in uris if not redirect_uri_allowed(u)]
        if bad:
            raise RegistrationError(
                "invalid_redirect_uri", "A redirect URI must be https, or http on a loopback address (127.0.0.1, [::1], localhost)."
            )
        metadata = client_info.model_dump(mode="json", exclude={"client_secret"})
        secret = client_info.client_secret
        at = _now()
        with self.db.tx() as c:
            # Forget the clients that were registered but never used, or whose
            # tokens have all expired, so that registering can't fill the disk.
            c.execute("DELETE FROM oauth_tokens WHERE expires_at <= ?", (at,))
            c.execute("DELETE FROM oauth_codes WHERE expires_at <= ?", (at,))
            c.execute(
                """DELETE FROM oauth_clients WHERE created_at <= ?
                   AND client_id NOT IN (SELECT client_id FROM oauth_tokens)
                   AND client_id NOT IN (SELECT client_id FROM oauth_codes)""",
                (at - CLIENT_IDLE,),
            )
            c.execute(
                "INSERT INTO oauth_clients (client_id, secret_hash, metadata, created_at) VALUES (?, ?, ?, ?)",
                (client_info.client_id, _hash(secret) if secret else None, json.dumps(metadata), at),
            )

    # -- authorization: the consent page does the rest

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        if params.resource is not None and not same_resource(params.resource, self.resource):
            raise AuthorizeError("invalid_target", f"This server issues tokens for {self.resource} only.")
        request = {
            "client": client.client_id,
            "redirect_uri": str(params.redirect_uri),
            "explicit": params.redirect_uri_provided_explicitly,
            "state": params.state,
            "challenge": params.code_challenge,
            "scopes": params.scopes or [SCOPE],
        }
        return f"{self.public_url}{OAUTH}/consent?request={self.signer.dumps('authorize', request, CONSENT_TTL)}"

    def consent_request(self, sealed: str | None) -> dict | None:
        """The authorization request sealed into a consent page's URL, or None
        when it is missing, forged or older than ten minutes."""
        return self.signer.loads("authorize", sealed)

    def issue_code(self, request: dict, account_id: int) -> str:
        """The code for an approved request, bound to its client, redirect URI,
        PKCE challenge and the account that approved it."""
        code = secrets.token_urlsafe(32)
        at = _now()
        with self.db.tx() as c:
            c.execute(
                """INSERT INTO oauth_codes (code_hash, client_id, account_id, grant_id, redirect_uri, redirect_explicit,
                   challenge, resource, scopes, expires_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    _hash(code),
                    request["client"],
                    account_id,
                    secrets.token_hex(16),
                    request["redirect_uri"],
                    1 if request["explicit"] else 0,
                    request["challenge"],
                    self.resource,
                    " ".join(request["scopes"]),
                    at + CODE_TTL,
                ),
            )
        return code

    async def load_authorization_code(self, client: OAuthClientInformationFull, authorization_code: str) -> AuthorizationCode | None:
        row = self.db.one("SELECT * FROM oauth_codes WHERE code_hash = ?", (_hash(authorization_code),))
        if row is None or row["client_id"] != client.client_id:
            return None
        if row["used_at"] is not None:
            # A code used twice was stolen, or replayed: revoke what it gave.
            self._revoke_grant(row["grant_id"])
            return None
        return AuthorizationCode(
            code=authorization_code,
            scopes=row["scopes"].split(),
            expires_at=row["expires_at"],
            client_id=row["client_id"],
            code_challenge=row["challenge"],
            redirect_uri=AnyUrl(row["redirect_uri"]),
            redirect_uri_provided_explicitly=bool(row["redirect_explicit"]),
            resource=row["resource"],
            subject=str(row["account_id"]),
        )

    async def exchange_authorization_code(self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode) -> OAuthToken:
        at = _now()
        with self.db.tx() as c:
            # Used once: of two exchanges at the same moment, one wins.
            cur = c.execute(
                "UPDATE oauth_codes SET used_at = ? WHERE code_hash = ? AND used_at IS NULL AND expires_at > ?",
                (at, _hash(authorization_code.code), at),
            )
            if cur.rowcount != 1:
                raise TokenError("invalid_grant", "The authorization code was already used or has expired.")
            row = c.execute("SELECT * FROM oauth_codes WHERE code_hash = ?", (_hash(authorization_code.code),)).fetchone()
            return self._issue(c, client.client_id, row["account_id"], row["grant_id"], row["scopes"].split(), at)

    def _issue(self, c, client_id: str, account_id: int, grant_id: str, scopes: list[str], at: int) -> OAuthToken:
        access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        for token, kind, ttl in ((access, "access", ACCESS_TTL), (refresh, "refresh", REFRESH_TTL)):
            c.execute(
                """INSERT INTO oauth_tokens (token_hash, kind, client_id, account_id, grant_id, resource, scopes, expires_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (_hash(token), kind, client_id, account_id, grant_id, self.resource, " ".join(scopes), at + ttl),
            )
        return OAuthToken(access_token=access, token_type="Bearer", expires_in=ACCESS_TTL, scope=" ".join(scopes), refresh_token=refresh)

    # -- tokens

    def _token_row(self, token: str, kind: str):
        return self.db.one(
            "SELECT * FROM oauth_tokens WHERE token_hash = ? AND kind = ? AND expires_at > ?", (_hash(token), kind, _now())
        )

    async def load_refresh_token(self, client: OAuthClientInformationFull, refresh_token: str) -> RefreshToken | None:
        row = self._token_row(refresh_token, "refresh")
        if row is None or row["client_id"] != client.client_id:
            return None
        return RefreshToken(
            token=refresh_token,
            client_id=row["client_id"],
            scopes=row["scopes"].split(),
            expires_at=row["expires_at"],
            resource=row["resource"],
            subject=str(row["account_id"]),
        )

    async def exchange_refresh_token(self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: list[str]) -> OAuthToken:
        at = _now()
        with self.db.tx() as c:
            row = c.execute(
                "SELECT * FROM oauth_tokens WHERE token_hash = ? AND kind = 'refresh' AND expires_at > ?",
                (_hash(refresh_token.token), at),
            ).fetchone()
            if row is None or row["client_id"] != client.client_id:
                raise TokenError("invalid_grant", "The refresh token was already used or has expired.")
            # Rotated: the old refresh token goes, and the new pair keeps the grant.
            c.execute("DELETE FROM oauth_tokens WHERE token_hash = ?", (row["token_hash"],))
            return self._issue(c, client.client_id, row["account_id"], row["grant_id"], scopes or row["scopes"].split(), at)

    async def load_access_token(self, token: str) -> AccessToken | None:
        row = self._token_row(token, "access")
        if row is None:
            return None
        return AccessToken(
            token=token,
            client_id=row["client_id"],
            scopes=row["scopes"].split(),
            expires_at=row["expires_at"],
            resource=row["resource"],
            subject=str(row["account_id"]),
            claims={"iss": self.issuer},
        )

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        row = self.db.one("SELECT grant_id FROM oauth_tokens WHERE token_hash = ?", (_hash(token.token),))
        if row is not None:
            self._revoke_grant(row["grant_id"])

    def _revoke_grant(self, grant_id: str) -> None:
        with self.db.tx() as c:
            c.execute("DELETE FROM oauth_tokens WHERE grant_id = ?", (grant_id,))

    async def exchange_identity_assertion(self, client, params) -> OAuthToken:
        raise TokenError("unsupported_grant_type", "Only the authorization code and refresh token grants are supported.")


class ClientSecretAuthenticator(ClientAuthenticator):
    """The SDK's client authentication, against a stored hash of the secret:
    the provider hands back the hash in the secret's place."""

    async def authenticate_request(self, request: Request) -> OAuthClientInformationFull:
        form = await request.form()
        client_id = form.get("client_id")
        if not isinstance(client_id, str) or not client_id:
            raise AuthenticationError("Missing client_id")
        client = await self.provider.get_client(client_id)
        if client is None:
            raise AuthenticationError("Invalid client_id")
        method = client.token_endpoint_auth_method
        presented: str | None = None
        if method == "client_secret_basic":
            header = request.headers.get("Authorization", "")
            if not header.startswith("Basic "):
                raise AuthenticationError("Missing or invalid Basic authentication in Authorization header")
            try:
                basic_id, presented = base64.b64decode(header[6:]).decode("utf-8").split(":", 1)
            except (ValueError, UnicodeDecodeError, binascii.Error):
                raise AuthenticationError("Invalid Basic authentication header") from None
            if unquote(basic_id) != client_id:
                raise AuthenticationError("Client ID mismatch in Basic auth")
            presented = unquote(presented)
        elif method == "client_secret_post":
            value = form.get("client_secret")
            presented = value if isinstance(value, str) else None
        elif method != "none":
            raise AuthenticationError(f"Unsupported auth method: {method}")
        stored = client.client_secret
        if method != "none":
            if not stored:
                raise AuthenticationError("Client is registered for secret-based authentication but has no stored secret")
            if not presented or not hmac.compare_digest(stored.encode(), _hash(presented).encode()):
                raise AuthenticationError("Invalid client_secret")
        return client


def metadata(public_url: str) -> OAuthMetadata:
    base = f"{public_url}{OAUTH}"
    return OAuthMetadata(
        issuer=AnyHttpUrl(issuer(public_url)),
        authorization_endpoint=AnyHttpUrl(f"{base}/authorize"),
        token_endpoint=AnyHttpUrl(f"{base}/token"),
        registration_endpoint=AnyHttpUrl(f"{base}/register"),
        revocation_endpoint=AnyHttpUrl(f"{base}/revoke"),
        scopes_supported=[SCOPE],
        response_types_supported=["code"],
        grant_types_supported=["authorization_code", "refresh_token"],
        token_endpoint_auth_methods_supported=["client_secret_post", "client_secret_basic", "none"],
        revocation_endpoint_auth_methods_supported=["client_secret_post", "client_secret_basic", "none"],
        code_challenge_methods_supported=["S256"],
    )


def _endpoint(handler, methods: list[str], cors: bool = True):
    app = RequestBodyLimitMiddleware(request_response(handler), DEFAULT_MAX_REQUEST_BODY_SIZE)
    if not cors:
        return app
    return CORSMiddleware(app, allow_origins="*", allow_methods=methods, allow_headers=[MCP_PROTOCOL_VERSION_HEADER])


def routes(provider: Provider) -> list[Route]:
    """The SDK's authorization server handlers, at this server's paths. The
    consent page is web.py's."""
    authenticator = ClientSecretAuthenticator(provider)
    meta = MetadataHandler(metadata(provider.public_url)).handle
    registration = RegistrationHandler(
        provider, ClientRegistrationOptions(enabled=True, valid_scopes=[SCOPE], default_scopes=[SCOPE])
    )
    well_known = "/.well-known/oauth-authorization-server"
    return [
        Route(f"{well_known}/contribute", _endpoint(meta, ["GET", "OPTIONS"]), methods=["GET", "OPTIONS"]),
        # Clients written before RFC 8414's path rule look at the root.
        Route(well_known, _endpoint(meta, ["GET", "OPTIONS"]), methods=["GET", "OPTIONS"]),
        # A browser is sent here, so no CORS.
        Route(f"{OAUTH}/authorize", _endpoint(AuthorizationHandler(provider).handle, [], cors=False), methods=["GET", "POST"]),
        Route(f"{OAUTH}/token", _endpoint(TokenHandler(provider, authenticator).handle, ["POST", "OPTIONS"]), methods=["POST", "OPTIONS"]),
        Route(f"{OAUTH}/register", _endpoint(registration.handle, ["POST", "OPTIONS"]), methods=["POST", "OPTIONS"]),
        Route(
            f"{OAUTH}/revoke",
            _endpoint(RevocationHandler(provider, authenticator).handle, ["POST", "OPTIONS"]),
            methods=["POST", "OPTIONS"],
        ),
    ]


def redirect_target(request: dict[str, Any], **params: str | None) -> str:
    """The client's redirect URI with the answer's parameters."""
    return construct_redirect_uri(request["redirect_uri"], **params)
