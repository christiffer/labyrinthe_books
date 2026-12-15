"""The contribute mode (MODE=contribute): accounts, Google sign-in against a
fake OpenID Connect provider, the account page, limits, suspension and the
admin page against a fake GitHub. Every person, address and name here is
made up."""

import base64
import html
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from starlette.testclient import TestClient

from labyrinthe_chat.contribute import accounts
from labyrinthe_chat.contribute.accounts import Limits, NameRefused
from labyrinthe_chat.contribute.auth import Signer
from labyrinthe_chat.contribute.db import MIGRATIONS, Database
from labyrinthe_chat.contribute.web import TERMS_VERSION, ContributeConfig, create_contribute_app
from labyrinthe_chat.checks import Checker
from labyrinthe_chat.index import RulesIndex

FIXTURE = Path(__file__).parent / "fixtures" / "index"
CHECKER = Checker.load(FIXTURE)
PUBLIC = "https://testserver"
IDP = "https://idp.test"
GITHUB = "https://github.test"
GITHUB_API = "https://api.github.test"
CLIENT_ID, CLIENT_SECRET = "client-123", "secret-456"
REPO = "example/rulebooks"


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class FakeProviders:
    """A fake Google (an OpenID Connect provider at IDP) and a fake GitHub."""

    def __init__(self) -> None:
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.kid = "key-1"
        self.codes: dict[str, dict] = {}
        self.github_codes: dict[str, str] = {}
        self.github_tokens: dict[str, str] = {}
        self.github_perms: dict[str, dict] = {}
        self.jwks_fetches = 0

    def jwks(self) -> dict:
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        return {"keys": [{**jwk, "kid": self.kid, "use": "sig", "alg": "RS256"}]}

    def id_token(self, claims: dict, key=None, kid=None) -> str:
        return jwt.encode(claims, key or self.key, algorithm="RS256", headers={"kid": kid or self.kid})

    def consent(self, authorize_url: str, sub: str, email: str, **claims) -> tuple[str, str]:
        """The user signing in at the provider: returns (code, state)."""
        q = {k: v[0] for k, v in parse_qs(urlsplit(authorize_url).query).items()}
        assert q["client_id"] == CLIENT_ID and q["response_type"] == "code"
        assert q["code_challenge_method"] == "S256" and "openid" in q["scope"].split()
        code = f"code-{len(self.codes)}"
        now = int(time.time())
        base = {
            "iss": IDP,
            "aud": CLIENT_ID,
            "sub": sub,
            "email": email,
            "email_verified": True,
            "nonce": q["nonce"],
            "iat": now,
            "exp": now + 3600,
        }
        self.codes[code] = {"claims": {**base, **claims}, "challenge": q["code_challenge"], "redirect_uri": q["redirect_uri"]}
        return code, q["state"]

    def handler(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url).split("?")[0]
        if url == f"{IDP}/.well-known/openid-configuration":
            return httpx.Response(
                200,
                json={
                    "issuer": IDP,
                    "authorization_endpoint": f"{IDP}/authorize",
                    "token_endpoint": f"{IDP}/token",
                    "jwks_uri": f"{IDP}/jwks",
                },
            )
        if url == f"{IDP}/jwks":
            self.jwks_fetches += 1
            return httpx.Response(200, json=self.jwks())
        form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
        if url == f"{IDP}/token":
            grant = self.codes.pop(form.get("code"), None)
            if (
                grant is None
                or form.get("client_id") != CLIENT_ID
                or form.get("client_secret") != CLIENT_SECRET
                or form.get("redirect_uri") != grant["redirect_uri"]
                or b64(hashlib.sha256(form.get("code_verifier", "").encode()).digest()) != grant["challenge"]
            ):
                return httpx.Response(400, json={"error": "invalid_grant"})
            token = grant.get("token") or self.id_token(grant["claims"], grant.get("key"), grant.get("kid"))
            return httpx.Response(200, json={"access_token": "at", "id_token": token, "token_type": "Bearer"})
        if url == f"{GITHUB}/login/oauth/access_token":
            login = self.github_codes.pop(form.get("code"), None)
            if login is None or form.get("client_secret") != "gh-secret":
                return httpx.Response(200, json={"error": "bad_verification_code"})
            token = f"gho_{login}"
            self.github_tokens[token] = login
            return httpx.Response(200, json={"access_token": token, "token_type": "bearer"})
        login = self.github_tokens.get(request.headers.get("authorization", "").removeprefix("Bearer "))
        if url == f"{GITHUB_API}/user":
            return httpx.Response(200, json={"login": login}) if login else httpx.Response(401)
        if url == f"{GITHUB_API}/repos/{REPO}":
            if not login:
                return httpx.Response(404)
            return httpx.Response(200, json={"full_name": REPO, "permissions": self.github_perms.get(login, {"pull": True})})
        return httpx.Response(404)


@pytest.fixture(scope="module")
def index():
    return RulesIndex.load(FIXTURE)


@pytest.fixture
def fake():
    return FakeProviders()


def make_config(tmp_path, **overrides):
    return ContributeConfig(
        **{
            "public_url": PUBLIC,
            "session_secret": "s" * 40,
            "google_client_id": CLIENT_ID,
            "google_client_secret": CLIENT_SECRET,
            "github_client_id": "gh-client",
            "github_client_secret": "gh-secret",
            "repo": REPO,
            "db_path": str(tmp_path / "contribute.sqlite"),
            "oidc_issuer": IDP,
            "github_url": GITHUB,
            "github_api_url": GITHUB_API,
            **overrides,
        }
    )


@pytest.fixture
def app(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    return create_contribute_app(index, make_config(tmp_path), CHECKER, http)


@pytest.fixture
def client(app):
    with TestClient(app, base_url=PUBLIC) as c:
        yield c


@pytest.fixture
def db(app):
    return app.contribute.db


def sign_in(client, fake, sub="g-1001", email="ada@example.test", **claims):
    r = client.get("/contribute/signin", follow_redirects=False)
    assert r.status_code == 302
    code, state = fake.consent(r.headers["location"], sub, email, **claims)
    return client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)


def csrf_of(page: str) -> str:
    return re.search(r'name="csrf" value="([^"]+)"', page).group(1)


def post(client, path, data, page_path="/contribute/account"):
    token = csrf_of(client.get(page_path).text)
    return client.post(path, data={"csrf": token, **data}, follow_redirects=False)


def ready_account(client, fake, name="Ada of the Marches", **kw):
    sign_in(client, fake, **kw)
    assert post(client, "/contribute/account/name", {"name": name}).status_code == 303
    assert post(client, "/contribute/account/terms", {"agree": "yes", "version": TERMS_VERSION}).status_code == 303


# --- the database ------------------------------------------------------------------


def test_migrations_are_versioned(tmp_path):
    path = tmp_path / "x.sqlite"
    db = Database(path)
    assert db.version == len(MIGRATIONS)
    assert db.one("PRAGMA journal_mode")[0] == "wal"
    tables = {r["name"] for r in db.query("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert {"accounts", "sent", "sessions"} <= tables
    db.close()
    # Opening it again applies nothing twice.
    assert Database(path).version == len(MIGRATIONS)


def test_newer_schema_is_refused(tmp_path):
    path = tmp_path / "x.sqlite"
    db = Database(path)
    db.conn.execute(f"PRAGMA user_version = {len(MIGRATIONS) + 1}")
    db.close()
    with pytest.raises(RuntimeError, match="newer"):
        Database(path)


# --- sign-in ---------------------------------------------------------------------------


def test_first_sign_in_creates_the_account_and_goes_to_the_account_page(client, fake, db):
    r = sign_in(client, fake)
    assert r.status_code == 303 and r.headers["location"] == "/contribute/account"
    cookie = r.headers["set-cookie"]
    assert "__Host-lc_session=" in cookie
    for attr in ("HttpOnly", "Secure", "SameSite=lax", "Path=/;"):
        assert attr.lower() in cookie.lower()
    (row,) = db.query("SELECT * FROM accounts")
    assert (row["provider"], row["subject"], row["email"], row["name"]) == ("google", "g-1001", "ada@example.test", None)
    # The session is stored hashed, never as the cookie's token.
    token = client.cookies.get("__Host-lc_session")
    (s,) = db.query("SELECT * FROM sessions")
    assert s["token_hash"] != token and s["token_hash"] == hashlib.sha256(token.encode()).hexdigest()
    page = client.get("/contribute/account").text
    assert "ada@example.test" in page and "choose the name" in page and "agree the terms" in page


def test_second_sign_in_reuses_the_account_and_updates_the_email(client, fake, db):
    sign_in(client, fake)
    sign_in(client, fake, email="ada.new@example.test")
    rows = db.query("SELECT email FROM accounts")
    assert [r["email"] for r in rows] == ["ada.new@example.test"]
    # Signing in again replaced the old session.
    assert len(db.query("SELECT * FROM sessions")) == 1


def test_ready_account_returns_to_next(client, fake):
    ready_account(client, fake)
    r = client.get("/contribute/signin", params={"next": "/contribute/suggest?ref=a:b"}, follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.headers["location"] == "/contribute/suggest?ref=a:b"


@pytest.mark.parametrize("target", ["https://evil.test/", "//evil.test/x", "/elsewhere", "/contribute/\\evil"])
def test_next_never_leaves_the_server(client, fake, target):
    ready_account(client, fake)
    r = client.get("/contribute/signin", params={"next": target}, follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.headers["location"] == "/contribute/account"


def test_wrong_state_is_refused(client, fake, db):
    r = client.get("/contribute/signin", follow_redirects=False)
    code, _ = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": "forged"}, follow_redirects=False)
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts")


def test_callback_without_the_flow_cookie_is_refused(client, fake, db):
    r = client.get("/contribute/signin", follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    client.cookies.clear()
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts")


@pytest.mark.parametrize(
    "claims, message",
    [
        ({"nonce": "other"}, "couldn't be verified"),
        ({"aud": "someone-else"}, "couldn't be verified"),
        ({"iss": "https://evil.test"}, "couldn't be verified"),
        ({"exp": int(time.time()) - 3600}, "couldn't be verified"),
        ({"email_verified": False}, "isn't verified"),
        ({"azp": "someone-else"}, "couldn't be verified"),
    ],
)
def test_bad_id_tokens_are_refused(client, fake, db, claims, message):
    r = sign_in(client, fake, **claims)
    assert r.status_code == 400 and message in html.unescape(r.text)
    assert not db.query("SELECT * FROM accounts")


def test_id_token_signed_by_another_key_is_refused(client, fake, db):
    r = client.get("/contribute/signin", follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    fake.codes[code]["key"] = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts")


def test_unsigned_id_token_is_refused(client, fake, db):
    r = client.get("/contribute/signin", follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    fake.codes[code]["token"] = jwt.encode(fake.codes[code]["claims"], None, algorithm="none", headers={"kid": fake.kid})
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts")


def test_rotated_key_is_fetched_again(client, fake):
    sign_in(client, fake)
    fetches = fake.jwks_fetches
    fake.key, fake.kid = rsa.generate_private_key(public_exponent=65537, key_size=2048), "key-2"
    client.cookies.clear()
    r = sign_in(client, fake)
    assert r.status_code == 303 and fake.jwks_fetches == fetches + 1


def test_pkce_verifier_must_match(client, fake, db):
    r = client.get("/contribute/signin", follow_redirects=False)
    code, state = fake.consent(r.headers["location"], "g-1001", "ada@example.test")
    fake.codes[code]["challenge"] = "not-the-challenge"
    r = client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts")


def test_flow_cookie_is_signed_and_expires():
    s = Signer("k" * 40)
    token = s.dumps("flow", {"s": "x"})
    assert s.loads("flow", token)["s"] == "x"
    assert s.loads("other", token) is None
    body, mac = token.split(".")
    assert s.loads("flow", body[:-2] + "AA." + mac) is None
    assert Signer("j" * 40).loads("flow", token) is None
    assert s.loads("flow", s.dumps("flow", {"s": "x"}, ttl=-1)) is None


def test_signed_out_account_page_offers_sign_in(client):
    r = client.get("/contribute/account")
    assert r.status_code == 200 and 'href="/contribute/signin"' in r.text


def test_sign_out(client, fake, db):
    sign_in(client, fake)
    r = post(client, "/contribute/signout", {})
    assert r.status_code == 303
    assert not db.query("SELECT * FROM sessions")
    assert 'href="/contribute/signin"' in client.get("/contribute/account").text


def test_expired_session_is_signed_out(client, fake, db):
    sign_in(client, fake)
    db.conn.execute("UPDATE sessions SET expires_at = 0")
    assert 'href="/contribute/signin"' in client.get("/contribute/account").text


# --- the credited name -------------------------------------------------------------


@pytest.mark.parametrize(
    "raw, expected",
    [("  Ada   of the Marches ", "Ada of the Marches"), ("Bo", "Bo"), ("Élise d'Arbre", "Élise d'Arbre"), ("x" * 40, "x" * 40), ("J.R. Tolkien", "J.R. Tolkien")],
)
def test_names_accepted(raw, expected):
    assert accounts.normalise_name(raw)[0] == expected


@pytest.mark.parametrize(
    "raw, why",
    [
        ("A", "2 to 40"),
        ("x" * 41, "2 to 40"),
        ("   ", "2 to 40"),
        ("ada@example.test", "email"),
        ("call me ada@example.test", "email"),
        ("Ada​Lovelace", "invisible"),
        ("Ada\x07", "invisible"),
        ("www.example.org", "web address"),
        ("Ada of example.com", "web address"),
        ("https://x", "web address"),
    ],
)
def test_names_refused(raw, why):
    with pytest.raises(NameRefused, match=why):
        accounts.normalise_name(raw)


def test_name_is_unique_case_insensitively(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a, _ = accounts.sign_in(db, "google", "1", "a@example.test")
    b, _ = accounts.sign_in(db, "google", "2", "b@example.test")
    accounts.set_name(db, a.id, "Ada of the Marches")
    with pytest.raises(NameRefused, match="Another contributor"):
        accounts.set_name(db, b.id, "ADA OF THE MARCHES")
    # Its own name, in another case, is fine.
    accounts.set_name(db, a.id, "ada of the marches")
    assert accounts.get(db, a.id).name == "ada of the marches"


def test_choose_and_change_the_name_on_the_page(client, fake, db):
    sign_in(client, fake)
    r = post(client, "/contribute/account/name", {"name": "Ada of the Marches"})
    assert r.status_code == 303
    page = client.get(r.headers["location"]).text
    assert "Your name is saved" in page and 'value="Ada of the Marches"' in page
    post(client, "/contribute/account/name", {"name": "Ada the Bold"})
    assert db.one("SELECT name FROM accounts")["name"] == "Ada the Bold"


def test_name_errors_are_shown_and_escaped(client, fake):
    sign_in(client, fake)
    r = post(client, "/contribute/account/name", {"name": "<b>@x.yz"})
    assert r.status_code == 400 and "email address" in r.text
    r = post(client, "/contribute/account/name", {"name": "<script>"})
    assert r.status_code == 303
    assert "<script>" not in client.get("/contribute/account").text


def test_taken_name_on_the_page(client, fake):
    ready_account(client, fake, name="Ada of the Marches")
    client.cookies.clear()
    sign_in(client, fake, sub="g-2002", email="bea@example.test")
    r = post(client, "/contribute/account/name", {"name": "ada OF the marches"})
    assert r.status_code == 400 and "Another contributor has that name" in r.text


# --- the terms ---------------------------------------------------------------------


def test_terms_flow(client, fake, db, app):
    sign_in(client, fake)
    page = client.get("/contribute/account").text
    assert "DRAFT" in page and "#568" in page
    r = post(client, "/contribute/account/terms", {"version": TERMS_VERSION})
    assert r.status_code == 400 and "Tick the box" in r.text
    r = post(client, "/contribute/account/terms", {"agree": "yes", "version": TERMS_VERSION})
    assert r.status_code == 303
    row = db.one("SELECT terms_version, terms_at FROM accounts")
    assert row["terms_version"] == TERMS_VERSION and row["terms_at"]
    # New terms: the account must agree again.
    app.contribute.config.terms_version = "draft-2"
    account = accounts.get(db, 1)
    assert account.missing("draft-2") == ["name", "terms"]
    page = client.get("/contribute/account").text
    assert "The terms have changed" in page
    # A form for the old version, open from before, doesn't count.
    r = post(client, "/contribute/account/terms", {"agree": "yes", "version": TERMS_VERSION})
    assert r.status_code == 400
    post(client, "/contribute/account/terms", {"agree": "yes", "version": "draft-2"})
    assert accounts.get(db, 1).terms_version == "draft-2"


def test_ready_account_page(client, fake):
    ready_account(client, fake)
    page = client.get("/contribute/account").text
    assert "ready to send suggestions" in page and "You agreed these terms" in page


# --- closing -----------------------------------------------------------------------


def test_closing_deletes_the_details_but_keeps_issue_numbers(client, fake, db):
    ready_account(client, fake)
    accounts.record_sent(db, 1, "suggestion", 901)
    accounts.record_sent(db, 1, "problem", 902)
    r = post(client, "/contribute/account/close", {})
    assert r.status_code == 400 and not db.query("SELECT * FROM accounts WHERE id = 1") == []
    r = post(client, "/contribute/account/close", {"confirm": "yes"})
    assert r.status_code == 200 and "closed" in r.text
    assert not db.query("SELECT * FROM accounts")
    assert not db.query("SELECT * FROM sessions")
    assert [(s["account_id"], s["issue_number"]) for s in db.query("SELECT * FROM sent ORDER BY id")] == [(None, 901), (None, 902)]
    # Signing in again starts a new account, and the name is free again.
    assert 'href="/contribute/signin"' in client.get("/contribute/account").text
    sign_in(client, fake)
    assert post(client, "/contribute/account/name", {"name": "Ada of the Marches"}).status_code == 303


# --- CSRF ---------------------------------------------------------------------------


def test_posts_without_the_csrf_token_are_refused(client, fake, db):
    sign_in(client, fake)
    for path in ("/contribute/account/name", "/contribute/account/terms", "/contribute/account/close", "/contribute/signout"):
        r = client.post(path, data={"name": "Ada", "agree": "yes", "confirm": "yes", "version": TERMS_VERSION})
        assert r.status_code == 403, path
        r = client.post(path, data={"csrf": "forged", "name": "Ada", "agree": "yes", "confirm": "yes"})
        assert r.status_code == 403, path
    assert db.one("SELECT name, terms_version FROM accounts")[:] == (None, None)


def test_posts_from_another_origin_are_refused(client, fake):
    sign_in(client, fake)
    token = csrf_of(client.get("/contribute/account").text)
    r = client.post("/contribute/account/name", data={"csrf": token, "name": "Ada"}, headers={"Origin": "https://evil.test"})
    assert r.status_code == 403
    r = client.post("/contribute/account/name", data={"csrf": token, "name": "Ada"}, headers={"Sec-Fetch-Site": "cross-site"})
    assert r.status_code == 403
    r = client.post(
        "/contribute/account/name", data={"csrf": token, "name": "Ada"}, headers={"Origin": PUBLIC}, follow_redirects=False
    )
    assert r.status_code == 303


def test_csrf_token_belongs_to_its_session(client, fake):
    sign_in(client, fake)
    old = csrf_of(client.get("/contribute/account").text)
    client.cookies.clear()
    sign_in(client, fake)
    r = client.post("/contribute/account/name", data={"csrf": old, "name": "Ada"})
    assert r.status_code == 403


def test_signed_out_posts_are_refused(client):
    assert client.post("/contribute/account/name", data={"csrf": "x", "name": "Ada"}).status_code == 403


def test_pages_send_security_headers(client):
    r = client.get("/contribute/account")
    assert "default-src 'none'" in r.headers["content-security-policy"]
    assert r.headers["x-frame-options"] == "DENY" and r.headers["referrer-policy"] == "no-referrer"
    assert r.headers["cache-control"] == "no-store"
    assert "<script" not in r.text and "http" not in r.text.replace('href="/contribute', "")


# --- limits -------------------------------------------------------------------------


def test_limit_per_account_with_time_travel(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a, _ = accounts.sign_in(db, "google", "1", "a@example.test")
    t0 = 1_800_000_000
    for i in range(20):
        assert accounts.can_send(db, a, at=t0 + i * 60).allowed
        accounts.record_sent(db, a.id, "suggestion", 100 + i, at=t0 + i * 60)
    check = accounts.can_send(db, a, at=t0 + 3600)
    assert not check.allowed and "20" in check.reason
    # The next one frees up when the first leaves the 24-hour window.
    assert check.next_at == t0 + 24 * 3600
    assert not accounts.can_send(db, a, at=check.next_at - 1).allowed
    assert accounts.can_send(db, a, at=check.next_at).allowed


def test_limit_counts_each_account_apart(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a, _ = accounts.sign_in(db, "google", "1", "a@example.test")
    b, _ = accounts.sign_in(db, "google", "2", "b@example.test")
    t0 = 1_800_000_000
    for i in range(20):
        accounts.record_sent(db, a.id, "problem", None, at=t0)
    assert not accounts.can_send(db, a, at=t0 + 1).allowed
    assert accounts.can_send(db, b, at=t0 + 1).allowed


def test_server_wide_limit(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    limits = Limits(per_day=5)
    t0 = 1_800_000_000
    people = [accounts.sign_in(db, "google", str(i), f"p{i}@example.test")[0] for i in range(5)]
    for i, p in enumerate(people):
        accounts.record_sent(db, p.id, "suggestion", None, at=t0 + i)
    # Closed accounts' requests still count.
    accounts.close(db, people[0].id)
    newcomer, _ = accounts.sign_in(db, "google", "new", "new@example.test")
    check = accounts.can_send(db, newcomer, limits, at=t0 + 10)
    assert not check.allowed and "everyone together" in check.reason and check.next_at == t0 + 24 * 3600
    assert not accounts.can_send(db, newcomer, limits, at=check.next_at - 1).allowed
    assert accounts.can_send(db, newcomer, limits, at=check.next_at).allowed


def test_record_sent_kinds(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    with pytest.raises(ValueError):
        accounts.record_sent(db, None, "spam", None)


# --- suspension ---------------------------------------------------------------------


def test_suspended_account_is_refused_with_the_reason(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a, _ = accounts.sign_in(db, "google", "1", "a@example.test")
    accounts.suspend(db, a.id, "  Sent  spam  ")
    check = accounts.can_send(db, accounts.get(db, a.id))
    assert not check.allowed and check.reason.endswith("Sent spam") and check.next_at is None
    accounts.lift(db, a.id)
    assert accounts.can_send(db, accounts.get(db, a.id)).allowed
    with pytest.raises(ValueError, match="reason"):
        accounts.suspend(db, a.id, "   ")


def test_suspended_account_page(client, fake, db):
    ready_account(client, fake)
    accounts.suspend(db, 1, "Sent spam")
    page = client.get("/contribute/account").text
    assert "suspended: Sent spam" in page and 'name="name"' not in page
    token = csrf_of(page)
    r = client.post("/contribute/account/name", data={"csrf": token, "name": "Another"})
    assert r.status_code == 400 and db.one("SELECT name FROM accounts")["name"] == "Ada of the Marches"
    # A suspended contributor can still close their account.
    assert client.post("/contribute/account/close", data={"csrf": token, "confirm": "yes"}).status_code == 200


# --- the admin page -------------------------------------------------------------------


def admin_sign_in(client, fake, login="committee-member", perms=None):
    fake.github_perms[login] = perms if perms is not None else {"pull": True, "push": True}
    r = client.get("/contribute/admin/signin", follow_redirects=False)
    assert r.status_code == 302
    q = {k: v[0] for k, v in parse_qs(urlsplit(r.headers["location"]).query).items()}
    assert r.headers["location"].startswith(f"{GITHUB}/login/oauth/authorize?") and q["code_challenge_method"] == "S256"
    fake.github_codes["gh-code"] = login
    return client.get("/contribute/admin/callback", params={"code": "gh-code", "state": q["state"]}, follow_redirects=False)


@pytest.mark.parametrize("perms", [{"push": True}, {"maintain": True}, {"admin": True}])
def test_writers_are_admitted(client, fake, perms):
    r = admin_sign_in(client, fake, perms=perms)
    assert r.status_code == 303 and r.headers["location"] == "/contribute/admin"
    assert "__Host-lc_admin=" in r.headers["set-cookie"]
    page = client.get("/contribute/admin").text
    assert "committee-member" in page and "No accounts yet" in page


@pytest.mark.parametrize("perms", [{"pull": True}, {"pull": True, "triage": True}, {}])
def test_readers_are_refused(client, fake, db, perms):
    r = admin_sign_in(client, fake, login="reader", perms=perms)
    assert r.status_code == 400 and "doesn't have write access" in html.unescape(r.text)
    assert not db.query("SELECT * FROM sessions")
    assert 'href="/contribute/admin/signin"' in client.get("/contribute/admin").text


def test_admin_wrong_state_is_refused(client, fake):
    client.get("/contribute/admin/signin", follow_redirects=False)
    fake.github_codes["gh-code"] = "committee-member"
    r = client.get("/contribute/admin/callback", params={"code": "gh-code", "state": "forged"})
    assert r.status_code == 400


def test_contributor_session_is_not_an_admin_session(client, fake, db):
    sign_in(client, fake)
    token = client.cookies.get("__Host-lc_session")
    client.cookies.set("__Host-lc_admin", token, path="/")
    assert 'href="/contribute/admin/signin"' in client.get("/contribute/admin").text


def test_admin_lists_suspends_and_lifts(client, fake, db):
    ready_account(client, fake)
    accounts.record_sent(db, 1, "suggestion", 901)
    client.cookies.clear()
    admin_sign_in(client, fake)
    page = client.get("/contribute/admin").text
    assert "Ada of the Marches" in page and "ada@example.test" in page and "<td>1</td>" in page and "Active" in page

    r = post(client, "/contribute/admin/suspend", {"account": "1", "reason": ""}, "/contribute/admin")
    assert r.status_code == 400 and accounts.get(db, 1).suspended_at is None
    r = post(client, "/contribute/admin/suspend", {"account": "1", "reason": "Sent <spam>"}, "/contribute/admin")
    assert r.status_code == 303
    assert accounts.get(db, 1).suspended_reason == "Sent <spam>"
    page = client.get("/contribute/admin").text
    assert "Sent &lt;spam&gt;" in page and ">Lift<" in page

    r = post(client, "/contribute/admin/lift", {"account": "1"}, "/contribute/admin")
    assert r.status_code == 303 and not accounts.get(db, 1).suspended
    assert post(client, "/contribute/admin/lift", {"account": "99"}, "/contribute/admin").status_code == 400


def test_admin_posts_need_csrf_and_an_admin(client, fake, db):
    ready_account(client, fake)
    # A contributor's session and CSRF token can't suspend.
    token = csrf_of(client.get("/contribute/account").text)
    assert client.post("/contribute/admin/suspend", data={"csrf": token, "account": "1", "reason": "x"}).status_code == 403
    admin_sign_in(client, fake)
    assert client.post("/contribute/admin/suspend", data={"account": "1", "reason": "x"}).status_code == 403
    assert client.post("/contribute/admin/suspend", data={"csrf": token, "account": "1", "reason": "x"}).status_code == 403
    assert not accounts.get(db, 1).suspended


def test_admin_sign_out(client, fake, db):
    admin_sign_in(client, fake)
    assert post(client, "/contribute/admin/signout", {}, "/contribute/admin").status_code == 303
    assert not db.query("SELECT * FROM sessions")


def test_admin_without_github_configured(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    app = create_contribute_app(index, make_config(tmp_path, github_client_id=None), CHECKER, http)
    with TestClient(app, base_url=PUBLIC) as c:
        assert c.get("/contribute/admin/signin").status_code == 503


# --- health and configuration ---------------------------------------------------------


def test_health_and_readiness(client, app):
    ok, body = app.contribute.ready()
    assert ok and body["database"] is True and body["entries"] > 0
    # Not on the app's port, which the ingress routes to (health.py).
    assert client.get("/healthz").status_code == 404
    assert client.get("/readyz").status_code == 404
    app.contribute.db.close()
    assert app.contribute.ready()[0] is False


def test_contribute_mode_serves_mcp_under_contribute_only(client):
    assert client.post("/mcp", json={}).status_code == 404


def test_config_from_env(tmp_path):
    env = {
        "PUBLIC_URL": "https://rules.example.test/",
        "SESSION_SECRET": "z" * 32,
        "GOOGLE_CLIENT_ID": "id",
        "GOOGLE_CLIENT_SECRET": "secret",
        "MAX_REQUESTS_PER_DAY": "50",
    }
    c = ContributeConfig.from_env(env)
    assert c.public_url == "https://rules.example.test" and c.max_requests_per_day == 50
    assert c.db_path == "/data/contribute.sqlite" and c.cookie_secure and c.github_client_id is None
    with pytest.raises(ValueError, match="SESSION_SECRET"):
        ContributeConfig.from_env({**env, "SESSION_SECRET": "short"})
    with pytest.raises(ValueError, match="GOOGLE_CLIENT_ID"):
        ContributeConfig.from_env({k: v for k, v in env.items() if k != "GOOGLE_CLIENT_ID"})
    with pytest.raises(ValueError, match="COOKIE_SECURE"):
        ContributeConfig.from_env({**env, "PUBLIC_URL": "http://localhost:8000"})
    local = ContributeConfig.from_env({**env, "PUBLIC_URL": "http://localhost:8000", "COOKIE_SECURE": "0"})
    assert not local.cookie_secure


def test_insecure_cookies_for_localhost(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    config = make_config(tmp_path, public_url="http://localhost:8000", cookie_secure=False)
    with TestClient(create_contribute_app(index, config, CHECKER, http), base_url="http://localhost:8000") as c:
        r = sign_in(c, fake)
        assert r.status_code == 303 and "lc_session=" in r.headers["set-cookie"]
        assert "__Secure-" not in r.headers["set-cookie"] and "secure" not in r.headers["set-cookie"].lower()


# --- read mode ------------------------------------------------------------------------------


def test_read_mode_loads_nothing_of_contribute():
    code = (
        "import sys, labyrinthe_chat.app; "
        "print(sorted(m for m in sys.modules if m.startswith('labyrinthe_chat.contribute') or m in ('jwt', 'sqlite3')))"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    assert out.strip() == "[]"


# --- reserve: the one gate before filing (review of #576) ---


def ready_db_account(db, sub="g-1", name="Ada"):
    a, _ = accounts.sign_in(db, "google", sub, f"{sub}@example.test")
    accounts.set_name(db, a.id, name)
    accounts.agree_terms(db, a.id, TERMS_VERSION)
    return accounts.get(db, a.id)


def test_reserve_needs_a_name_and_the_current_terms(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a, _ = accounts.sign_in(db, "google", "g-1", "g@example.test")
    sent, check = accounts.reserve(db, a, "suggestion", TERMS_VERSION)
    assert sent is None and "choose a name" in check.reason and "agree" in check.reason
    accounts.set_name(db, a.id, "Ada")
    accounts.agree_terms(db, a.id, "old")
    sent, check = accounts.reserve(db, accounts.get(db, a.id), "suggestion", TERMS_VERSION)
    assert sent is None and "agree the current terms" in check.reason
    accounts.agree_terms(db, a.id, TERMS_VERSION)
    sent, check = accounts.reserve(db, accounts.get(db, a.id), "suggestion", TERMS_VERSION)
    assert sent and check.allowed


def test_reserve_refuses_while_the_terms_are_a_draft(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    sent, check = accounts.reserve(db, ready_db_account(db), "suggestion", TERMS_VERSION, accepting=False)
    assert sent is None and "isn't open" in check.reason


def test_reserve_under_draft_terms_only_for_the_named_accounts(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    named, other = ready_db_account(db, "g-1"), ready_db_account(db, "g-2", "Bea")
    accepting = frozenset({"g-1@example.test"})
    sent, check = accounts.reserve(db, other, "suggestion", TERMS_VERSION, accepting=accepting)
    assert sent is None and "isn't open" in check.reason
    sent, check = accounts.reserve(db, named, "suggestion", TERMS_VERSION, accepting=accepting)
    assert sent and check.allowed


def test_draft_terms_accounts_from_env(monkeypatch):
    from labyrinthe_chat.contribute import web

    monkeypatch.setattr(web, "terms_text", lambda: "DRAFT: placeholder")
    assert web.accepting({}) is False
    assert web.accepting({"ALLOW_DRAFT_TERMS": "1"}) is True
    assert web.accepting({"DRAFT_TERMS_ACCOUNTS": "a@example.test"}) is False
    assert web.accepting({"ALLOW_DRAFT_TERMS": "1", "DRAFT_TERMS_ACCOUNTS": " A@Example.test, ,b@example.test"}) == frozenset(
        {"a@example.test", "b@example.test"}
    )
    monkeypatch.setattr(web, "terms_text", lambda: "1. Final terms.")
    assert web.accepting({"ALLOW_DRAFT_TERMS": "1", "DRAFT_TERMS_ACCOUNTS": "a@example.test"}) is True


def test_the_everyone_total_says_the_last_24_hours(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a = ready_db_account(db)
    accounts.reserve(db, a, "suggestion", TERMS_VERSION, Limits(per_day=1))
    check = accounts.can_send(db, ready_db_account(db, "g-2", "Bea"), Limits(per_day=1))
    assert check.reason == "Suggestions and reports from everyone together have reached the total for the last 24 hours."


def test_the_too_many_requests_page(client):
    r = client.get("/contribute/too-many")
    assert r.status_code == 429 and r.headers["retry-after"] == "60" and r.headers["cache-control"] == "no-store"
    assert "Wait a minute, then go back and try again" in r.text


def test_reserve_counts_at_once_and_release_gives_it_back(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a = ready_db_account(db)
    limits = Limits(per_account=2, per_day=100)
    first, _ = accounts.reserve(db, a, "suggestion", TERMS_VERSION, limits)
    second, _ = accounts.reserve(db, a, "problem", TERMS_VERSION, limits)
    third, check = accounts.reserve(db, a, "suggestion", TERMS_VERSION, limits)
    assert first and second and third is None and not check.allowed
    accounts.release(db, second)  # GitHub refused it
    accounts.filed(db, first, 901)
    again, _ = accounts.reserve(db, a, "suggestion", TERMS_VERSION, limits)
    assert again
    accounts.release(db, first)  # filed: not given back
    assert db.one("SELECT issue_number FROM sent WHERE id = ?", (first,))["issue_number"] == 901


def test_account_ids_are_never_reused(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a = ready_db_account(db, "g-1", "Ada")
    accounts.close(db, a.id)
    b, _ = accounts.sign_in(db, "google", "g-2", "g2@example.test")
    assert b.id != a.id


def test_fullwidth_email_name_refused():
    with pytest.raises(NameRefused):
        accounts.normalise_name("ada＠example．com")


def test_chunked_body_over_the_cap_refused(client, fake):
    sign_in(client, fake)
    token = client.cookies.get("__Host-lc_session")

    sent = []

    def chunks():
        for _ in range(64):
            sent.append(1)
            yield b"x" * 1024

    r = client.post(
        "/contribute/account/name",
        content=chunks(),
        headers={"content-type": "application/x-www-form-urlencoded", "origin": "https://rules.example.test"},
    )
    assert token and r.status_code == 403
    assert len(sent) < 64  # stopped reading past the cap


# --- the anonymous marker and new accounts (owner's decisions) ---


def test_closing_a_suspended_account_keeps_the_suspension(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a = ready_db_account(db)
    accounts.suspend(db, a.id, "Sent spam")
    accounts.close(db, a.id, key=b"k")
    row = db.one("SELECT * FROM closed")
    assert row and "g-1" not in row["identity"] and row["suspended_reason"] == "Sent spam"
    assert db.one("SELECT COUNT(*) FROM accounts")[0] == 0  # the details are gone
    again, created = accounts.sign_in(db, "google", "g-1", "g-1@example.test", key=b"k")
    assert created and again.suspended and again.suspended_reason == "Sent spam"
    assert db.one("SELECT COUNT(*) FROM closed")[0] == 0
    other, _ = accounts.sign_in(db, "google", "g-2", "g-2@example.test", key=b"k")
    assert not other.suspended


def test_closing_keeps_the_days_count(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    a = ready_db_account(db)
    limits = Limits(per_account=2, per_new_account=2)
    for _ in range(2):
        sent, _ = accounts.reserve(db, a, "suggestion", TERMS_VERSION, limits)
        accounts.filed(db, sent, 900 + sent)
    accounts.close(db, a.id, key=b"k")
    b, _ = accounts.sign_in(db, "google", "g-1", "g-1@example.test", key=b"k")
    assert not accounts.can_send(db, b, limits).allowed


def test_closing_a_quiet_account_leaves_no_marker(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    c = ready_db_account(db, "g-3", "Cleo")
    accounts.close(db, c.id, key=b"k")
    assert db.one("SELECT COUNT(*) FROM closed")[0] == 0


def test_a_new_account_sends_three_a_day_in_its_first_week(tmp_path):
    db = Database(tmp_path / "x.sqlite")
    t0 = 1_800_000_000
    a, _ = accounts.sign_in(db, "google", "g-1", "g@example.test", at=t0)
    for i in range(3):
        assert accounts.can_send(db, a, at=t0 + i).allowed
        accounts.record_sent(db, a.id, "suggestion", None, at=t0 + i)
    check = accounts.can_send(db, a, at=t0 + 10)
    assert not check.allowed and "first week" in check.reason
    week = t0 + accounts.NEW_FOR + 10
    assert accounts.can_send(db, a, at=week).allowed
