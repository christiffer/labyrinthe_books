"""Filing requests as GitHub issues through the GitHub App "Labyrinthe
suggestions" (docs/architecture/contributing.md, Filing), which has Issues:
read and write on the repository and nothing else.

The App signs a short JWT with its private key (RS256, `iss` the App's id),
trades it for an installation token (an hour), and files with that token.
The token is cached until five minutes before it expires, and fetched again
once if GitHub refuses it.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime

import httpx
import jwt

GITHUB_API = "https://api.github.com"
API_VERSION = "2022-11-28"
# Fetch a new installation token this long before the old one expires.
TOKEN_MARGIN = 5 * 60


class GitHubError(Exception):
    """GitHub refused the request or couldn't be reached. The message holds
    no token and no request text; it is logged, not shown to contributors.
    `unsure`: the request may have been carried out all the same (a timeout
    after it was sent, or a 5xx)."""

    def __init__(self, message: str, unsure: bool = False) -> None:
        super().__init__(message)
        self.unsure = unsure


@dataclass(frozen=True)
class Issue:
    number: int
    url: str  # the issue's page (html_url)


@dataclass
class GitHubApp:
    app_id: str
    installation_id: str
    private_key: str  # PEM
    repo: str  # owner/name
    http: httpx.AsyncClient
    api_url: str = GITHUB_API
    _token: str | None = None
    _token_expires: float = 0.0
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def __post_init__(self) -> None:
        self.api_url = self.api_url.rstrip("/")
        try:
            # Fail at start-up, not at the first filing, on a key that can't sign.
            jwt.encode({"iss": self.app_id}, self.private_key, algorithm="RS256")
        except (ValueError, TypeError, jwt.PyJWTError) as e:
            raise ValueError(f"GITHUB_APP_PRIVATE_KEY isn't an RSA private key in PEM: {type(e).__name__}") from None

    def app_jwt(self, at: float | None = None) -> str:
        """The App's own token, for asking an installation token: valid for
        nine minutes, issued a minute back for clock drift (GitHub allows ten)."""
        now = int(time.time() if at is None else at)
        return jwt.encode({"iat": now - 60, "exp": now + 9 * 60, "iss": str(self.app_id)}, self.private_key, algorithm="RS256")

    def _headers(self, token: str, scheme: str = "Bearer") -> dict[str, str]:
        return {
            "Authorization": f"{scheme} {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "labyrinthe-chat",
        }

    async def installation_token(self, fresh: bool = False) -> str:
        async with self._lock:
            if not fresh and self._token and time.time() < self._token_expires - TOKEN_MARGIN:
                return self._token
            url = f"{self.api_url}/app/installations/{self.installation_id}/access_tokens"
            try:
                r = await self.http.post(url, headers=self._headers(self.app_jwt()))
            except httpx.HTTPError as e:
                raise GitHubError("GitHub couldn't be reached.") from e
            if r.status_code != 201:
                raise GitHubError(f"GitHub refused the App's sign-in ({r.status_code}).")
            body = _json(r)
            token, expires = body.get("token"), body.get("expires_at")
            if not isinstance(token, str):
                raise GitHubError("GitHub gave the App no token.")
            self._token = token
            self._token_expires = _timestamp(expires) if isinstance(expires, str) else time.time() + 3600
            return token

    async def create_issue(self, title: str, body: str, labels: list[str]) -> Issue:
        """Files an issue. Raises GitHubError."""
        url = f"{self.api_url}/repos/{self.repo}/issues"
        payload = {"title": title, "body": body, "labels": labels}
        for attempt in range(2):
            token = await self.installation_token(fresh=attempt > 0)
            try:
                r = await self.http.post(url, json=payload, headers=self._headers(token))
            except (httpx.ConnectError, httpx.ConnectTimeout) as e:
                raise GitHubError("GitHub couldn't be reached.") from e
            except httpx.HTTPError as e:
                # Sent, perhaps taken: the answer was lost.
                raise GitHubError(f"GitHub's answer was lost ({type(e).__name__}).", unsure=True) from e
            if r.status_code == 401 and attempt == 0:
                continue  # the token was revoked or expired early: fetch another, once
            break
        if r.status_code != 201:
            raise GitHubError(f"GitHub refused the request ({r.status_code}).", unsure=r.status_code >= 500)
        issue = _json(r)
        number, page = issue.get("number"), issue.get("html_url")
        if not isinstance(number, int) or not isinstance(page, str):
            raise GitHubError("GitHub's answer had no issue in it.", unsure=True)
        return Issue(number, page)

    async def find_issue(self, since: float, match: Callable[[str], bool]) -> Issue | None:
        """The issue a bot (the App) opened since `since` whose body `match`es,
        or None: after an unsure `create_issue`, whether GitHub took it.
        Raises GitHubError. Lists the repository's issues (not search, whose
        index lags) updated since then, newest first."""
        url = f"{self.api_url}/repos/{self.repo}/issues"
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since - 60))
        params = {"state": "all", "since": stamp, "sort": "created", "direction": "desc", "per_page": "100"}
        for attempt in range(2):
            token = await self.installation_token(fresh=attempt > 0)
            try:
                r = await self.http.get(url, params=params, headers=self._headers(token))
            except httpx.HTTPError as e:
                raise GitHubError("GitHub couldn't be reached.") from e
            if r.status_code == 401 and attempt == 0:
                continue
            break
        if r.status_code != 200:
            raise GitHubError(f"GitHub refused the list of issues ({r.status_code}).")
        try:
            items = r.json()
        except ValueError:
            items = None
        if not isinstance(items, list):
            raise GitHubError("GitHub's answer had no list of issues in it.")
        for item in items:
            if not isinstance(item, dict) or "pull_request" in item:
                continue
            user = item.get("user") if isinstance(item.get("user"), dict) else {}
            body, number, page = item.get("body"), item.get("number"), item.get("html_url")
            if user.get("type") != "Bot" or not isinstance(body, str) or not isinstance(number, int) or not isinstance(page, str):
                continue
            if match(body):
                return Issue(number, page)
        return None


def _json(r: httpx.Response) -> dict:
    try:
        body = r.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _timestamp(text: str) -> float:
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return time.time() + 3600
