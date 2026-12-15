"""Sign-in: Google through OpenID Connect for contributors (authorization code
with PKCE, state and nonce, the ID token checked against Google's keys), and
GitHub OAuth for the committee's admin page (admitted with write access to
the repository, checked at each sign-in).

The flow's state, nonce and PKCE verifier travel in a short-lived cookie
signed with SESSION_SECRET, so that nothing is stored before sign-in.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass, field
from urllib.parse import urlencode

import httpx
import jwt

GOOGLE_ISSUER = "https://accounts.google.com"
# Google's ID tokens name their issuer either way.
GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
GITHUB_URL = "https://github.com"
GITHUB_API = "https://api.github.com"
JWKS_TTL = 60 * 60
FLOW_TTL = 10 * 60
CLOCK_SKEW = 60


class SignInError(Exception):
    """A sign-in that failed; the message is safe to show."""


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class Signer:
    """HMAC-SHA256 signatures with SESSION_SECRET, each for one purpose."""

    def __init__(self, secret: str) -> None:
        self.key = secret.encode()

    def mac(self, purpose: str, value: str) -> str:
        return _b64(hmac.new(self.key, f"{purpose}\0{value}".encode(), hashlib.sha256).digest())

    def dumps(self, purpose: str, data: dict, ttl: int = FLOW_TTL) -> str:
        body = _b64(json.dumps({**data, "exp": int(time.time()) + ttl}, separators=(",", ":")).encode())
        return f"{body}.{self.mac(purpose, body)}"

    def loads(self, purpose: str, token: str | None) -> dict | None:
        """The data, or None if the token is missing, forged or expired."""
        if not token or token.count(".") != 1:
            return None
        body, mac = token.split(".")
        if not hmac.compare_digest(mac, self.mac(purpose, body)):
            return None
        try:
            data = json.loads(_unb64(body))
        except ValueError:
            return None
        if not isinstance(data, dict) or not isinstance(data.get("exp"), int) or data["exp"] < time.time():
            return None
        return data


def _json(r: httpx.Response) -> dict:
    try:
        body = r.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def pkce_pair() -> tuple[str, str]:
    """A PKCE code verifier and its S256 challenge."""
    verifier = secrets.token_urlsafe(48)
    return verifier, _b64(hashlib.sha256(verifier.encode()).digest())


@dataclass
class Identity:
    provider: str
    subject: str
    email: str


@dataclass
class GoogleClient:
    """An OpenID Connect relying party for Google (or, in tests, a fake
    provider at another issuer)."""

    client_id: str
    client_secret: str
    redirect_uri: str
    http: httpx.AsyncClient
    issuer: str = GOOGLE_ISSUER
    _config: dict | None = None
    _jwks: dict = field(default_factory=dict)
    _jwks_at: float = 0.0

    @property
    def issuers(self) -> tuple[str, ...]:
        return GOOGLE_ISSUERS if self.issuer == GOOGLE_ISSUER else (self.issuer,)

    async def config(self) -> dict:
        if self._config is None:
            r = await self.http.get(f"{self.issuer}/.well-known/openid-configuration")
            r.raise_for_status()
            self._config = r.json()
        return self._config

    async def authorize_url(self, state: str, nonce: str, challenge: str) -> str:
        cfg = await self.config()
        query = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": "openid email",
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "select_account",
        }
        return f"{cfg['authorization_endpoint']}?{urlencode(query)}"

    async def _key(self, kid: str | None) -> jwt.PyJWK:
        for attempt in range(2):
            stale = time.monotonic() - self._jwks_at > JWKS_TTL
            if attempt or stale or not self._jwks:
                cfg = await self.config()
                r = await self.http.get(cfg["jwks_uri"])
                r.raise_for_status()
                self._jwks = {k.get("kid"): k for k in r.json().get("keys", [])}
                self._jwks_at = time.monotonic()
            if kid in self._jwks:
                return jwt.PyJWK(self._jwks[kid])
        raise SignInError("The sign-in provider's key wasn't found.")

    async def identity(self, code: str, verifier: str, nonce: str) -> Identity:
        """Exchanges the code for an ID token, checks it, and returns who
        signed in."""
        cfg = await self.config()
        try:
            r = await self.http.post(
                cfg["token_endpoint"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": self.redirect_uri,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code_verifier": verifier,
                },
                headers={"Accept": "application/json"},
            )
        except httpx.HTTPError as e:
            raise SignInError("The sign-in provider couldn't be reached.") from e
        id_token = _json(r).get("id_token") if r.status_code == 200 else None
        if not isinstance(id_token, str):
            raise SignInError("The sign-in provider refused the sign-in.")
        try:
            header = jwt.get_unverified_header(id_token)
            key = await self._key(header.get("kid"))
            claims = jwt.decode(
                id_token,
                key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=list(self.issuers),
                leeway=CLOCK_SKEW,
                options={"require": ["iss", "aud", "exp", "iat", "sub"]},
            )
        except jwt.PyJWTError as e:
            raise SignInError("The sign-in couldn't be verified.") from e
        if not isinstance(claims.get("nonce"), str) or not hmac.compare_digest(claims["nonce"], nonce):
            raise SignInError("The sign-in couldn't be verified.")
        if "azp" in claims and claims["azp"] != self.client_id:
            raise SignInError("The sign-in couldn't be verified.")
        if claims.get("email_verified") is not True or not claims.get("email"):
            raise SignInError("Your Google account's email address isn't verified.")
        return Identity("google", str(claims["sub"]), str(claims["email"]))


@dataclass
class GitHubClient:
    """GitHub OAuth for the admin page. The user's token is used once, to
    read who they are and their permission on the repository, then dropped."""

    client_id: str
    client_secret: str
    redirect_uri: str
    repo: str
    http: httpx.AsyncClient
    web_url: str = GITHUB_URL
    api_url: str = GITHUB_API

    def authorize_url(self, state: str, challenge: str) -> str:
        query = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "state": state,
            "scope": "",
            "allow_signup": "false",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        return f"{self.web_url}/login/oauth/authorize?{urlencode(query)}"

    async def committee_login(self, code: str, verifier: str) -> str:
        """The GitHub login of a user with write access to the repository.
        Raises SignInError for anyone else."""
        try:
            r = await self.http.post(
                f"{self.web_url}/login/oauth/access_token",
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "redirect_uri": self.redirect_uri,
                    "code_verifier": verifier,
                },
                headers={"Accept": "application/json"},
            )
            token = _json(r).get("access_token") if r.status_code == 200 else None
            if not token:
                raise SignInError("GitHub refused the sign-in.")
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
            user = await self.http.get(f"{self.api_url}/user", headers=headers)
            if user.status_code != 200:
                raise SignInError("GitHub refused the sign-in.")
            login = _json(user).get("login")
            if not isinstance(login, str):
                raise SignInError("GitHub refused the sign-in.")
            repo = await self.http.get(f"{self.api_url}/repos/{self.repo}", headers=headers)
        except httpx.HTTPError as e:
            raise SignInError("GitHub couldn't be reached.") from e
        perms = _json(repo).get("permissions") if repo.status_code == 200 else None
        perms = perms if isinstance(perms, dict) else {}
        if not any(perms.get(p) is True for p in ("push", "maintain", "admin")):
            raise SignInError(f"{login} doesn't have write access to {self.repo}.")
        return login
