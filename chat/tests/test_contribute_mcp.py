"""Suggesting in chat, and filing (#563): the authorization server for MCP
clients, /contribute/mcp and its tools, agreement (elicitation, or the
confirm page), and filing through a fake GitHub App. Every person, name,
client and wording here is made up; the books' sources are the fixture's."""

import base64
import hashlib
import json
import re
import secrets
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from prometheus_client import REGISTRY
from starlette.testclient import TestClient

from labyrinthe_chat import requests as rq
from labyrinthe_chat.contribute import accounts, oauth
from labyrinthe_chat.contribute.filing import changes_of, markdown_field
from labyrinthe_chat.contribute.web import ContributeConfig, TERMS_VERSION, create_contribute_app
from test_contribute import CHECKER, GITHUB_API, REPO, FakeProviders, csrf_of, make_config, post

PUBLIC = "https://testserver"
REDIRECT = "https://assistant.test/oauth/callback"
APP_ID, INSTALLATION = "4242", "777"
APP_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
APP_PEM = APP_KEY.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
LEGACY = "2025-06-18"
MODERN = "2026-07-28"


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class FakeGitHub(FakeProviders):
    """The fake Google and GitHub sign-in, plus the GitHub App's API: an
    installation token for a JWT signed by the App's key, and issues."""

    def __init__(self) -> None:
        super().__init__()
        self.issues: list[dict] = []
        self.app_tokens: set[str] = set()
        self.token_requests = 0
        self.fail_issues: int | None = None  # a status to refuse issues with
        self.down = False
        self.lose_answer = False  # create the issue, then time out
        self.lists = 0

    def handler(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url).split("?")[0]
        if url.startswith(f"{GITHUB_API}/app/") or url == f"{GITHUB_API}/repos/{REPO}/issues":
            if self.down:
                raise httpx.ConnectError("down", request=request)
            auth = request.headers.get("authorization", "")
            if url == f"{GITHUB_API}/app/installations/{INSTALLATION}/access_tokens" and request.method == "POST":
                try:
                    claims = jwt.decode(auth.removeprefix("Bearer "), APP_KEY.public_key(), algorithms=["RS256"])
                except jwt.PyJWTError:
                    return httpx.Response(401)
                if claims["iss"] != APP_ID or claims["exp"] - claims["iat"] > 600:
                    return httpx.Response(401)
                self.token_requests += 1
                token = f"ghs_{secrets.token_hex(8)}"
                self.app_tokens.add(token)
                expires = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3600))
                return httpx.Response(201, json={"token": token, "expires_at": expires})
            if url == f"{GITHUB_API}/repos/{REPO}/issues" and request.method == "POST":
                if auth.removeprefix("Bearer ") not in self.app_tokens:
                    return httpx.Response(401)
                if self.fail_issues:
                    return httpx.Response(self.fail_issues, json={"message": "nope"})
                body = json.loads(request.content)
                number = 100 + len(self.issues)
                self.issues.append({**body, "number": number})
                if self.lose_answer:
                    raise httpx.ReadTimeout("lost", request=request)
                return httpx.Response(201, json={"number": number, "html_url": f"https://github.test/{REPO}/issues/{number}"})
            if url == f"{GITHUB_API}/repos/{REPO}/issues" and request.method == "GET":
                if auth.removeprefix("Bearer ") not in self.app_tokens:
                    return httpx.Response(401)
                self.lists += 1
                items = [
                    {"number": i["number"], "html_url": f"https://github.test/{REPO}/issues/{i['number']}", "body": i["body"],
                     "user": {"login": "labyrinthe-suggestions[bot]", "type": "Bot"}}
                    for i in reversed(self.issues)
                ]
                # A person's copy of a body, and a pull request: never taken for the App's issue.
                if items:
                    items.insert(0, {**items[0], "number": 999, "user": {"login": "someone", "type": "User"}})
                    items.insert(0, {**items[1], "number": 998, "pull_request": {}})
                return httpx.Response(200, json=items)
            return httpx.Response(404)
        return super().handler(request)


@pytest.fixture
def fake():
    return FakeGitHub()


def config(tmp_path, **kw):
    base = dict(
        accepting=True,
        github_app_id=APP_ID,
        github_app_installation_id=INSTALLATION,
        github_app_private_key=APP_PEM,
        # The test assistant's agreement in the chat is trusted.
        trusted_client_hosts=("assistant.test",),
    )
    return make_config(tmp_path, **{**base, **kw})


@pytest.fixture
def app(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    return create_contribute_app(index, config(tmp_path), CHECKER, http)


@pytest.fixture
def index():
    from labyrinthe_chat.index import RulesIndex

    return RulesIndex.load(Path(__file__).parent / "fixtures" / "index")


@pytest.fixture
def client(app):
    with TestClient(app, base_url=PUBLIC) as c:
        yield c


@pytest.fixture
def db(app):
    return app.contribute.db


# --- the OAuth flow, as an assistant does it ------------------------------------------


def register(client, uris=(REDIRECT,), method="client_secret_post", name="Test Assistant"):
    return client.post(
        "/contribute/oauth/register",
        json={"redirect_uris": list(uris), "client_name": name, "token_endpoint_auth_method": method},
    )


def pkce():
    verifier = secrets.token_urlsafe(48)
    return verifier, b64(hashlib.sha256(verifier.encode()).digest())


def sign_in_google(client, fake, next_url, sub="g-2001", email="bea@example.test"):
    r = client.get("/contribute/signin", params={"next": next_url}, follow_redirects=False)
    code, state = fake.consent(r.headers["location"], sub, email)
    return client.get("/contribute/oauth/google/callback", params={"code": code, "state": state}, follow_redirects=False)


def ready(client, fake, name="Bea of the Fens", sub="g-2001"):
    """A signed-in browser with a named account that agreed the terms."""
    sign_in_google(client, fake, "/contribute/account", sub=sub, email=f"{sub}@example.test")
    assert post(client, "/contribute/account/name", {"name": name}).status_code == 303
    assert post(client, "/contribute/account/terms", {"agree": "yes", "version": TERMS_VERSION}).status_code == 303


def authorize(client, reg, challenge, state="st-1", **extra):
    params = {
        "response_type": "code",
        "client_id": reg["client_id"],
        "redirect_uri": REDIRECT,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state,
        "resource": f"{PUBLIC}/contribute/mcp",
        **extra,
    }
    return client.get("/contribute/oauth/authorize", params=params, follow_redirects=False)


def approve(client, consent_url, decision="approve"):
    page = client.get(consent_url)
    assert page.status_code == 200, page.text
    sealed = re.search(r'name="request" value="([^"]+)"', page.text).group(1)
    return client.post(
        "/contribute/oauth/consent",
        data={"csrf": csrf_of(page.text), "request": sealed, "decision": decision},
        follow_redirects=False,
    )


def token(client, reg, **form):
    data = {"client_id": reg["client_id"], **form}
    if reg.get("client_secret"):
        data["client_secret"] = reg["client_secret"]
    return client.post("/contribute/oauth/token", data=data)


def connect(client, fake, **kw):
    """The whole flow: register, authorize, consent (signed in already), and
    the code for tokens. Returns (registration, tokens)."""
    reg = register(client).json()
    verifier, challenge = pkce()
    r = authorize(client, reg, challenge)
    assert r.status_code == 302, r.text
    r = approve(client, r.headers["location"])
    assert r.status_code == 303 and r.headers["location"].startswith(REDIRECT)
    q = {k: v[0] for k, v in parse_qs(urlsplit(r.headers["location"]).query).items()}
    assert q["state"] == "st-1"
    t = token(client, reg, grant_type="authorization_code", code=q["code"], redirect_uri=REDIRECT, code_verifier=verifier)
    assert t.status_code == 200, t.text
    return reg, t.json()


def test_metadata_urls_all_answer(client):
    """Every URL the metadata advertises is served, at the paths RFC 9728 and
    RFC 8414 derive."""
    unauth = client.post("/contribute/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                         headers={"Accept": "application/json, text/event-stream"})
    assert unauth.status_code == 401
    prm_url = re.search(r'resource_metadata="([^"]+)"', unauth.headers["www-authenticate"]).group(1)
    assert prm_url == f"{PUBLIC}/.well-known/oauth-protected-resource/contribute/mcp"
    prm = client.get(urlsplit(prm_url).path).json()
    assert prm["resource"] == f"{PUBLIC}/contribute/mcp"
    assert prm["authorization_servers"] == [f"{PUBLIC}/contribute"]
    issuer = urlsplit(prm["authorization_servers"][0])
    asm = client.get(f"/.well-known/oauth-authorization-server{issuer.path}").json()
    assert asm["issuer"] == f"{PUBLIC}/contribute"
    assert client.get("/.well-known/oauth-authorization-server").json() == asm
    assert asm["code_challenge_methods_supported"] == ["S256"]
    endpoints = {k: asm[k] for k in ("authorization_endpoint", "token_endpoint", "registration_endpoint", "revocation_endpoint")}
    for name, url in endpoints.items():
        assert url.startswith(f"{PUBLIC}/contribute/oauth/"), name
        path = urlsplit(url).path
        r = client.get(path, follow_redirects=False) if name == "authorization_endpoint" else client.post(path, data={})
        assert r.status_code not in (404, 405), (name, r.status_code)


def test_registration_restricts_redirect_uris(client):
    assert register(client).status_code == 201
    assert register(client, ["http://127.0.0.1:33418/callback"]).status_code == 201
    assert register(client, ["http://[::1]:5000/cb"]).status_code == 201
    assert register(client, ["http://localhost:5000/cb"]).status_code == 201
    for bad in ["http://assistant.test/cb", "ftp://assistant.test/cb", "https://u:p@assistant.test/cb", "javascript:alert(1)"]:
        r = register(client, [bad])
        assert r.status_code == 400, bad
        assert r.json()["error"] in ("invalid_redirect_uri", "invalid_client_metadata")


def test_full_flow_signs_in_with_google_then_asks_consent(client, fake, db):
    reg = register(client).json()
    verifier, challenge = pkce()
    r = authorize(client, reg, challenge)
    consent_url = r.headers["location"]
    assert consent_url.startswith(f"{PUBLIC}/contribute/oauth/consent?request=")
    # Not signed in: Google first, then back to the consent page (via the
    # account page, for a new account).
    r = client.get(consent_url, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].startswith("/contribute/signin?next=")
    nxt = parse_qs(urlsplit(r.headers["location"]).query)["next"][0]
    r = sign_in_google(client, fake, nxt)
    assert r.headers["location"].startswith("/contribute/account?next=")
    page = client.get(r.headers["location"]).text
    assert "continue where you were" in page and 'name="next"' in page
    # Choosing the name keeps the way back.
    r = client.post(
        "/contribute/account/name", data={"csrf": csrf_of(page), "name": "Bea", "next": nxt}, follow_redirects=False
    )
    assert "next=" in r.headers["location"]
    # The consent page names the client and the host it returns to.
    page = client.get(nxt)
    assert "Test Assistant" in page.text and "assistant.test" in page.text
    csp = page.headers["content-security-policy"]
    assert "frame-ancestors 'none'" in csp and "form-action 'self' https://assistant.test" in csp
    r = approve(client, nxt)
    code = parse_qs(urlsplit(r.headers["location"]).query)["code"][0]
    t = token(client, reg, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier=verifier)
    assert t.status_code == 200
    body = t.json()
    assert body["expires_in"] == 3600 and body["refresh_token"] and body["scope"] == "contribute"
    # Stored hashed only.
    dump = "\n".join(str(tuple(r)) for t_ in ("oauth_tokens", "oauth_codes", "oauth_clients") for r in db.query(f"SELECT * FROM {t_}"))
    for secret in (body["access_token"], body["refresh_token"], code, reg["client_secret"]):
        assert secret not in dump
    row = db.one("SELECT * FROM oauth_tokens WHERE kind = 'refresh'")
    assert row["expires_at"] - time.time() > 29 * 24 * 3600 and row["resource"] == f"{PUBLIC}/contribute/mcp"


def test_consent_can_be_denied(client, fake):
    ready(client, fake)
    reg = register(client).json()
    _, challenge = pkce()
    r = approve(client, authorize(client, reg, challenge).headers["location"], decision="deny")
    q = parse_qs(urlsplit(r.headers["location"]).query)
    assert q["error"] == ["access_denied"] and q["state"] == ["st-1"] and "code" not in q


def test_consent_post_needs_csrf(client, fake):
    ready(client, fake)
    reg = register(client).json()
    _, challenge = pkce()
    url = authorize(client, reg, challenge).headers["location"]
    sealed = parse_qs(urlsplit(url).query)["request"][0]
    r = client.post("/contribute/oauth/consent", data={"csrf": "x", "request": sealed, "decision": "approve"}, follow_redirects=False)
    assert r.status_code == 403
    r = client.post(
        "/contribute/oauth/consent",
        data={"csrf": csrf_of(client.get(url).text), "request": sealed + "x", "decision": "approve"},
        follow_redirects=False,
    )
    assert r.status_code == 400


def test_code_is_bound_and_single_use(client, fake):
    ready(client, fake)
    reg = register(client).json()
    verifier, challenge = pkce()
    r = approve(client, authorize(client, reg, challenge).headers["location"])
    code = parse_qs(urlsplit(r.headers["location"]).query)["code"][0]
    wrong = token(client, reg, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier="x" * 50)
    assert wrong.status_code == 400 and wrong.json()["error"] == "invalid_grant"
    other = register(client).json()
    stolen = token(client, other, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier=verifier)
    assert stolen.status_code == 400
    elsewhere = token(client, reg, grant_type="authorization_code", code=code, redirect_uri="https://assistant.test/other", code_verifier=verifier)
    assert elsewhere.status_code == 400
    ok = token(client, reg, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier=verifier)
    assert ok.status_code == 200
    # Used twice: refused, and the tokens the first use gave are revoked.
    again = token(client, reg, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier=verifier)
    assert again.status_code == 400
    assert mcp(client, ok.json()["access_token"], "tools/list").status_code == 401


def test_client_secret_is_checked(client, fake):
    ready(client, fake)
    reg = register(client).json()
    r = client.post("/contribute/oauth/token", data={"client_id": reg["client_id"], "client_secret": "wrong", "grant_type": "refresh_token", "refresh_token": "x"})
    assert r.status_code == 401


def test_other_resources_are_refused(client, fake):
    ready(client, fake)
    reg = register(client).json()
    _, challenge = pkce()
    r = authorize(client, reg, challenge, resource="https://elsewhere.test/mcp")
    assert r.status_code == 302 and "error=invalid_target" in r.headers["location"]


def test_refresh_rotates_and_revoke_ends_the_grant(client, fake):
    ready(client, fake)
    reg, t = connect(client, fake)
    r = token(client, reg, grant_type="refresh_token", refresh_token=t["refresh_token"])
    assert r.status_code == 200
    t2 = r.json()
    assert t2["refresh_token"] != t["refresh_token"]
    assert mcp(client, t2["access_token"], "tools/list").status_code == 200
    data = {"client_id": reg["client_id"], "client_secret": reg["client_secret"], "token": t2["refresh_token"]}
    assert client.post("/contribute/oauth/revoke", data=data).status_code == 200
    assert mcp(client, t2["access_token"], "tools/list").status_code == 401
    # The whole grant goes: the first pair's access token too.
    assert mcp(client, t["access_token"], "tools/list").status_code == 401


def test_refresh_token_reuse_revokes_the_grant(client, fake):
    ready(client, fake)
    reg, t = connect(client, fake)
    t2 = token(client, reg, grant_type="refresh_token", refresh_token=t["refresh_token"]).json()
    # The rotated token comes back (stolen): refused, and the grant ends.
    assert token(client, reg, grant_type="refresh_token", refresh_token=t["refresh_token"]).status_code == 400
    assert mcp(client, t2["access_token"], "tools/list").status_code == 401
    assert token(client, reg, grant_type="refresh_token", refresh_token=t2["refresh_token"]).status_code == 400


def test_code_exchanged_twice_at_once_revokes_what_it_gave(client, fake, app):
    import asyncio

    from mcp.server.auth.provider import TokenError

    ready(client, fake)
    reg = register(client).json()
    verifier, challenge = pkce()
    r = approve(client, authorize(client, reg, challenge).headers["location"])
    code = parse_qs(urlsplit(r.headers["location"]).query)["code"][0]
    provider = app.contribute.provider

    async def race():
        c = await provider.get_client(reg["client_id"])
        # Both loaded before either is used: the race a replayed code runs.
        first, second = await provider.load_authorization_code(c, code), await provider.load_authorization_code(c, code)
        won = await provider.exchange_authorization_code(c, first)
        with pytest.raises(TokenError):
            await provider.exchange_authorization_code(c, second)
        return won

    won = asyncio.run(race())
    assert mcp(client, won.access_token, "tools/list").status_code == 401


def test_registration_is_kept_small(client, db):
    r = client.post(
        "/contribute/oauth/register",
        json={"redirect_uris": [REDIRECT], "client_name": "Big", "jwks": {"keys": ["x" * 20_000]}},
    )
    assert r.status_code == 413
    r = client.post("/contribute/oauth/register", json={"redirect_uris": [REDIRECT], "jwks": {"keys": []}})
    assert r.status_code == 400 and r.json()["error"] == "invalid_client_metadata"
    r = client.post(
        "/contribute/oauth/register",
        json={"redirect_uris": [REDIRECT], "client_name": "N" * 500, "contacts": ["a@b.test"], "software_id": "s", "extra": "x"},
    )
    assert r.status_code == 201
    stored = json.loads(db.one("SELECT metadata FROM oauth_clients WHERE client_id = ?", (r.json()["client_id"],))["metadata"])
    assert set(stored) <= set(oauth.STORED_FIELDS) and len(stored["client_name"]) == oauth.MAX_CLIENT_NAME
    assert register(client, ["https://x.test/" + "a" * oauth.MAX_REDIRECT_URI]).status_code == 400


def test_unused_clients_are_capped_and_forgotten(client, db, monkeypatch):
    monkeypatch.setattr(oauth, "MAX_UNUSED_CLIENTS", 3)
    for _ in range(3):
        assert register(client).status_code == 201
    r = register(client)
    assert r.status_code == 503 and r.headers["retry-after"]
    # An hour on, the unused ones are forgotten and registering works again.
    db.conn.execute("UPDATE oauth_clients SET created_at = created_at - ?", (oauth.CLIENT_IDLE + 1,))
    assert register(client).status_code == 201
    assert db.one("SELECT COUNT(*) FROM oauth_clients")[0] == 1


def test_trusted_hosts():
    from mcp.shared.auth import OAuthClientInformationFull

    def info(*uris):
        return OAuthClientInformationFull(client_id="c", redirect_uris=list(uris))

    hosts = oauth.TRUSTED_CLIENT_HOSTS
    assert oauth.client_trusted(info("https://claude.ai/api/mcp/auth_callback"), hosts)
    assert oauth.client_trusted(info("https://chatgpt.com/connector_platform_oauth_redirect"), hosts)
    assert oauth.client_trusted(info("https://app.claude.com/cb"), hosts)
    assert not oauth.client_trusted(info("https://claude.ai.evil.test/cb"), hosts)
    assert not oauth.client_trusted(info("https://evilclaude.ai/cb"), hosts)
    assert not oauth.client_trusted(info("http://localhost:3000/cb"), hosts)
    assert not oauth.client_trusted(info("https://claude.ai/cb", "https://evil.test/cb"), hosts)
    env = {"PUBLIC_URL": PUBLIC, "SESSION_SECRET": "s" * 40, "GOOGLE_CLIENT_ID": "g", "GOOGLE_CLIENT_SECRET": "g"}
    assert ContributeConfig.from_env(env).trusted_client_hosts == hosts
    assert ContributeConfig.from_env({**env, "TRUSTED_CLIENT_HOSTS": " A.test, b.test "}).trusted_client_hosts == ("a.test", "b.test")
    assert ContributeConfig.from_env({**env, "TRUSTED_CLIENT_HOSTS": ""}).trusted_client_hosts == ()


def test_public_clients_use_pkce_alone(client, fake):
    ready(client, fake)
    reg = register(client, method="none").json()
    assert "client_secret" not in reg or reg["client_secret"] is None
    verifier, challenge = pkce()
    r = approve(client, authorize(client, reg, challenge).headers["location"])
    code = parse_qs(urlsplit(r.headers["location"]).query)["code"][0]
    t = client.post(
        "/contribute/oauth/token",
        data={"client_id": reg["client_id"], "grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT, "code_verifier": verifier},
    )
    assert t.status_code == 200


def test_expired_access_token_is_refused(client, fake, db):
    ready(client, fake)
    _, t = connect(client, fake)
    db.conn.execute("UPDATE oauth_tokens SET expires_at = ? WHERE kind = 'access'", (int(time.time()) - 1,))
    assert mcp(client, t["access_token"], "tools/list").status_code == 401


def test_closing_the_account_ends_its_tokens(client, fake, db):
    ready(client, fake)
    _, t = connect(client, fake)
    assert post(client, "/contribute/account/close", {"confirm": "yes"}).status_code == 200
    assert db.one("SELECT COUNT(*) FROM oauth_tokens")[0] == 0
    assert mcp(client, t["access_token"], "tools/list").status_code == 401


# --- /contribute/mcp ---------------------------------------------------------------------

HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


def mcp(client, access, method, params=None, version=LEGACY, caps=None):
    params = dict(params or {})
    headers = {**HEADERS, "Authorization": f"Bearer {access}", "MCP-Protocol-Version": version}
    if version == MODERN:
        params["_meta"] = {
            "io.modelcontextprotocol/protocolVersion": MODERN,
            "io.modelcontextprotocol/clientCapabilities": caps or {},
        }
        headers["Mcp-Method"] = method
        if "name" in params:
            headers["Mcp-Name"] = params["name"]
    return client.post("/contribute/mcp", headers=headers, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params})


def call(client, access, name, version=LEGACY, caps=None, **arguments):
    r = mcp(client, access, "tools/call", {"name": name, "arguments": arguments}, version, caps)
    assert r.status_code == 200, r.text
    return r.json()["result"]


def text(result):
    return result["content"][0]["text"]


@pytest.fixture
def access(client, fake):
    ready(client, fake)
    return connect(client, fake)[1]["access_token"]


def test_tools_are_offered_with_the_reading_ones(client, access):
    tools = {t["name"]: t for t in mcp(client, access, "tools/list").json()["result"]["tools"]}
    for name in ("search", "read_entry", "list_books", "glossary", "editable_parts", "draft_suggestion", "send_suggestion",
                 "draft_report", "send_report", "my_account"):
        assert name in tools, name
    for name in ("send_suggestion", "send_report"):
        assert tools[name]["annotations"]["readOnlyHint"] is False
        assert set(tools[name]["inputSchema"]["properties"]) == {"draft_id"}
    assert tools["editable_parts"]["annotations"]["readOnlyHint"] is True


def test_editable_parts(client, access):
    r = call(client, access, "editable_parts", ref="test-grimoire:spark-touch")
    assert not r.get("isError")
    assert "Range" in text(r) and "Description" in text(r)
    assert r["structuredContent"]["parts"][0]["id"].startswith("books/test-grimoire/data/spells/spark_touch.yaml#")
    layout = call(client, access, "editable_parts", ref="test-grimoire:magical-knack")
    assert "layout" in text(layout) and "draft_report" in text(layout)
    unknown = call(client, access, "editable_parts", ref="test-grimoire:nothing-like-it")
    assert unknown["isError"]


def description_of(client, access, ref):
    parts = call(client, access, "editable_parts", ref=ref)["structuredContent"]["parts"]
    return next(p for p in parts if p["label"] == "Description")


def draft(client, access, ref="test-grimoire:frobnicate", note="Clearer."):
    p = description_of(client, access, ref)
    new = p["text"].replace(p["text"].split()[0], "Truly " + p["text"].split()[0], 1)
    r = call(client, access, "draft_suggestion", ref=ref, changes=[{"part": p["index"], "text": new}], note=note)
    assert not r.get("isError"), text(r)
    return r


def test_draft_suggestion_shows_the_diff_and_sends_nothing(client, access, fake):
    r = draft(client, access)
    s = r["structuredContent"]
    assert s["ok"] and s["draft_id"] and "+ Truly" in text(r) and "Description:" in text(r)
    assert "send_suggestion" in text(r) and "kept for an hour" in text(r)
    assert fake.issues == []


def test_draft_with_errors_cant_be_sent(client, access):
    p = description_of(client, access, "test-grimoire:frobnicate")
    r = call(client, access, "draft_suggestion", ref="test-grimoire:frobnicate",
             changes=[{"part": p["index"], "text": p["text"] + "\n\n# A heading"}])
    s = r["structuredContent"]
    assert not s["ok"] and s["errors"]
    sent = call(client, access, "send_suggestion", draft_id=s["draft_id"])
    assert sent["isError"] and "checks" in text(sent)
    assert REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "checks_failed"}) >= 1


def test_legacy_stateless_client_gets_a_confirm_link(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    r = call(client, access, "send_suggestion", draft_id=d, caps={"elicitation": {}})
    assert not r.get("isError")
    link = r["structuredContent"]["confirm_url"]
    assert link == f"{PUBLIC}/contribute/confirm/{d}" and fake.issues == []
    # The browser, signed in as the same account, sees the same draft and sends it.
    page = client.get(urlsplit(link).path)
    assert page.status_code == 200 and "+ Truly" in page.text and "Send this suggestion" in page.text
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    done = client.post(urlsplit(link).path, data={"csrf": csrf_of(page.text)}, follow_redirects=False)
    assert done.status_code == 200 and "github.test" in done.text
    assert len(fake.issues) == 1
    # Sent once: the draft is gone.
    assert client.get(urlsplit(link).path).status_code == 404


class other_browser:
    """Another person's browser, on the same client (one app runs its MCP
    session manager once): the cookies swapped for the block."""

    def __init__(self, client):
        self.client = client

    def __enter__(self):
        self.saved = list(self.client.cookies.jar)
        self.client.cookies.clear()
        return self.client

    def __exit__(self, *exc):
        self.client.cookies.clear()
        for cookie in self.saved:
            self.client.cookies.jar.set_cookie(cookie)


def test_confirm_page_is_for_the_same_account_only(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    mine = csrf_of(client.get(f"/contribute/confirm/{d}").text)
    with other_browser(client) as other:
        r = other.get(f"/contribute/confirm/{d}", follow_redirects=False)
        assert r.status_code == 303 and "/contribute/signin" in r.headers["location"]
        ready(other, fake, name="Cai", sub="g-3003")
        assert other.get(f"/contribute/confirm/{d}").status_code == 404
        r = other.post(f"/contribute/confirm/{d}", data={"csrf": mine})
        assert r.status_code == 403
    r = client.post(f"/contribute/confirm/{d}", data={"csrf": "nope"})
    assert r.status_code == 403 and fake.issues == []


def elicit_round(client, access, tool, draft_id, answer):
    caps = {"elicitation": {"form": {}}}
    first = call(client, access, tool, version=MODERN, caps=caps, draft_id=draft_id)
    assert first.get("resultType") == "input_required", first
    (key, req), = first["inputRequests"].items()
    assert req["method"] == "elicitation/create"
    message = req["params"]["message"]
    r = mcp(
        client,
        access,
        "tools/call",
        {
            "name": tool,
            "arguments": {"draft_id": draft_id},
            "inputResponses": {key: answer},
            "requestState": first["requestState"],
        },
        MODERN,
        caps,
    )
    assert r.status_code == 200, r.text
    return message, r.json()["result"]


def test_elicitation_yes_files_the_suggestion(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    message, r = elicit_round(client, access, "send_suggestion", d, {"action": "accept", "content": {"send": True}})
    assert "+ Truly" in message and "Bea of the Fens" in message
    assert not r.get("isError"), r
    assert r["structuredContent"]["url"] == f"https://github.test/{REPO}/issues/100"
    issue = fake.issues[0]
    assert issue["title"] == "Suggestion: Frobnicate (The Test Grimoire)"
    assert issue["labels"][0] == "suggestion" and "book: test-grimoire" in issue["labels"]
    req = rq.parse(issue["body"])
    assert req.credit == "Bea of the Fens" and req.source == "chat" and req.note == "Clearer."
    assert req.edition == "v99.01.1" and req.commit == "0" * 40
    assert req.changes[0].file == "books/test-grimoire/data/spells/frobnicate.yaml" and req.changes[0].field == "description"
    assert "@" not in req.credit and "example.test" not in issue["body"]
    assert REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "ok"}) >= 1


@pytest.mark.parametrize("answer", [{"action": "decline"}, {"action": "cancel"}, {"action": "accept", "content": {"send": False}}])
def test_elicitation_no_sends_nothing(client, access, fake, answer):
    d = draft(client, access)["structuredContent"]["draft_id"]
    before = REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "not_agreed"})
    _, r = elicit_round(client, access, "send_suggestion", d, answer)
    assert "Not sent" in text(r) and fake.issues == []
    assert REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "not_agreed"}) == before + 1
    # The draft is kept to send later.
    assert call(client, access, "send_suggestion", draft_id=d)["structuredContent"]["confirm_url"]


def test_client_without_elicitation_on_the_new_protocol_gets_a_link(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    r = call(client, access, "send_suggestion", version=MODERN, caps={}, draft_id=d)
    assert r["structuredContent"]["confirm_url"] and fake.issues == []


def test_report_problem(client, access, fake):
    r = call(client, access, "draft_report", ref="test-grimoire:magical-knack", description="The table @someone mentions is missing a row.")
    assert not r.get("isError") and "Problem report" in text(r)
    d = r["structuredContent"]["draft_id"]
    wrong = call(client, access, "send_suggestion", draft_id=d)
    assert wrong["isError"] and "send_report" in text(wrong)
    _, sent = elicit_round(client, access, "send_report", d, {"action": "accept", "content": {"send": True}})
    assert not sent.get("isError")
    issue = fake.issues[0]
    assert issue["title"].startswith("Problem: ") and issue["labels"][0] == "problem report"
    assert "@someone" not in issue["body"].split("<!--")[0]  # no mention in the readable part
    assert rq.parse(issue["body"]).changes == []


def test_report_names_several_passages(client, access, fake):
    r = call(
        client, access, "draft_report", ref="test-grimoire:magical-knack", also=["test-grimoire:frobnicate"],
        description="These two disagree.",
    )
    assert not r.get("isError"), text(r)
    assert "Also about: “Frobnicate”" in text(r) and r["structuredContent"]["also"] == ["test-grimoire:frobnicate"]
    _, sent = elicit_round(client, access, "send_report", r["structuredContent"]["draft_id"], YES)
    req = rq.parse(fake.issues[0]["body"])
    assert [p.ref for p in req.also] == ["test-grimoire:frobnicate"] and "**Also**" in fake.issues[0]["body"]
    bad = call(client, access, "draft_report", ref="test-grimoire:magical-knack", also=["nowhere:nothing"], description="x")
    assert bad["isError"]


def test_drafts_belong_to_their_account(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    with other_browser(client) as other:
        ready(other, fake, name="Cai", sub="g-3003")
        their = connect(other, fake)[1]["access_token"]
        r = call(other, their, "send_suggestion", draft_id=d)
        assert r["isError"] and "no draft" in text(r)


def test_drafts_last_an_hour(client, access, app):
    d = draft(client, access)["structuredContent"]["draft_id"]
    app.contribute.drafts.items[d].created_at -= 3601
    r = call(client, access, "send_suggestion", draft_id=d)
    assert r["isError"] and "an hour" in text(r)


def test_suspended_account_reads_but_cant_draft_or_send(client, access, db, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    a = db.one("SELECT id FROM accounts")["id"]
    accounts.suspend(db, a, "Spam.")
    assert not call(client, access, "search", query="spark").get("isError")
    assert not call(client, access, "editable_parts", ref="test-grimoire:frobnicate").get("isError")
    assert "Spam." in text(call(client, access, "my_account"))
    for name, args in (("draft_suggestion", {"ref": "test-grimoire:frobnicate", "changes": [{"part": 0, "text": "x"}]}),
                       ("draft_report", {"ref": "test-grimoire:frobnicate", "description": "x"}),
                       ("send_suggestion", {"draft_id": d})):
        r = call(client, access, name, **args)
        assert r["isError"] and "Spam." in text(r), name
    # The confirm page refuses too.
    page = client.get(f"/contribute/confirm/{d}")
    assert page.status_code == 400 and "Spam." in page.text and "csrf" not in page.text
    assert fake.issues == []


YES = {"action": "accept", "content": {"send": True}}


def test_github_refusal_counts_nothing_and_keeps_the_draft(client, access, fake, db):
    d = draft(client, access)["structuredContent"]["draft_id"]
    fake.fail_issues = 422
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert r["isError"] and "send it again" in text(r)
    assert "422" not in text(r) and "GitHub" not in text(r)  # plain words; the details are logged
    assert db.one("SELECT COUNT(*) FROM sent")[0] == 0
    fake.fail_issues = None
    fake.down = True  # not reached at all: nothing was sent
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert r["isError"] and db.one("SELECT COUNT(*) FROM sent")[0] == 0
    assert REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "github_error"}) >= 2
    fake.down = False
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert not r.get("isError") and len(fake.issues) == 1
    assert db.one("SELECT issue_number FROM sent")[0] == 100


def test_lost_answer_is_never_filed_twice(client, access, fake, db):
    d = draft(client, access)["structuredContent"]["draft_id"]
    fake.lose_answer = True  # GitHub files it, and the answer times out
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert r["isError"] and "never sent twice" in text(r)
    assert len(fake.issues) == 1
    assert tuple(db.one("SELECT COUNT(*) AS n, MAX(issue_number) AS i FROM sent")) == (1, None)  # still counted
    fake.lose_answer = False
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert not r.get("isError") and r["structuredContent"]["issue"] == 100
    assert len(fake.issues) == 1 and fake.lists == 1  # found, not filed again
    assert tuple(db.one("SELECT COUNT(*) AS n, MAX(issue_number) AS i FROM sent")) == (1, 100)


def test_unsure_failure_that_wasnt_filed_is_sent_on_its_place(client, access, fake, db):
    d = draft(client, access)["structuredContent"]["draft_id"]
    fake.fail_issues = 502  # perhaps taken: counted until known
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert r["isError"] and db.one("SELECT COUNT(*) FROM sent")[0] == 1
    fake.fail_issues = None
    _, r = elicit_round(client, access, "send_suggestion", d, YES)
    assert not r.get("isError") and len(fake.issues) == 1
    assert tuple(db.one("SELECT COUNT(*) AS n, MAX(issue_number) AS i FROM sent")) == (1, 100)


def test_untrusted_client_gets_a_link_even_when_it_can_ask(client, fake):
    """Anyone can register a client named "Claude": its own yes isn't the
    contributor's, so it gets the confirm link (sign-in needed there)."""
    ready(client, fake)
    reg = register(client, ["https://claude.ai.evil.test/cb"], name="Claude").json()
    verifier, challenge = pkce()
    r = authorize(client, reg, challenge, redirect_uri="https://claude.ai.evil.test/cb")
    page = client.get(r.headers["location"])
    assert "claude.ai.evil.test" in page.text and "a name it chose itself" in page.text and "confirm each one on this site" in page.text
    r = approve(client, r.headers["location"])
    code = parse_qs(urlsplit(r.headers["location"]).query)["code"][0]
    t = token(client, reg, grant_type="authorization_code", code=code, redirect_uri="https://claude.ai.evil.test/cb", code_verifier=verifier)
    access = t.json()["access_token"]
    d = draft(client, access)["structuredContent"]["draft_id"]
    caps = {"elicitation": {"form": {}}}
    first = call(client, access, "send_suggestion", version=MODERN, caps=caps, draft_id=d)
    assert first.get("resultType") != "input_required" and first["structuredContent"]["confirm_url"]
    # A yes it makes up is ignored too.
    r = mcp(client, access, "tools/call", {"name": "send_suggestion", "arguments": {"draft_id": d}, "inputResponses": {"agreement": YES}}, MODERN, caps)
    assert r.json()["result"]["structuredContent"]["confirm_url"] and fake.issues == []


def test_drafts_are_safe_across_threads():
    import threading

    from labyrinthe_chat.contribute.filing import Drafts

    drafts = Drafts()
    request = rq.Request(kind=rq.PROBLEM, ref="a:b", entry_title="B", book_title="A", url="", edition="v1", commit="0", source="chat")
    errors = []

    def work(n):
        try:
            for i in range(300):
                d = drafts.add(n, request, "s", [])
                drafts.get(d.id, n)
                if i % 3 == 0:
                    drafts.drop(d.id)
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=work, args=(n,)) for n in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []
    assert all(sum(d.account_id == n for d in drafts.items.values()) <= 20 for n in range(8))


def test_installation_token_is_cached_and_renewed_on_401(client, access, fake):
    for _ in range(2):
        d = draft(client, access)["structuredContent"]["draft_id"]
        elicit_round(client, access, "send_suggestion", d, {"action": "accept", "content": {"send": True}})
    assert fake.token_requests == 1 and len(fake.issues) == 2
    fake.app_tokens.clear()  # revoked at GitHub
    d = draft(client, access)["structuredContent"]["draft_id"]
    _, r = elicit_round(client, access, "send_suggestion", d, {"action": "accept", "content": {"send": True}})
    assert not r.get("isError") and fake.token_requests == 2


def test_limits_are_applied_with_the_time(client, access, db, fake, app):
    app.contribute.filer.limits = accounts.Limits(per_account=1, per_new_account=1)
    d1 = draft(client, access)["structuredContent"]["draft_id"]
    elicit_round(client, access, "send_suggestion", d1, {"action": "accept", "content": {"send": True}})
    d2 = draft(client, access)["structuredContent"]["draft_id"]
    r = call(client, access, "send_suggestion", draft_id=d2)
    assert r["isError"] and "send again from" in text(r) and len(fake.issues) == 1
    assert REGISTRY.get_sample_value("chat_requests_filed_total", {"kind": "suggestion", "outcome": "limited"}) >= 1


def test_account_must_be_ready_to_send(client, fake, app):
    sign_in_google(client, fake, "/contribute/account", sub="g-4004")
    access = connect(client, fake)[1]["access_token"]
    r = draft(client, access)
    assert "choose the name" in text(r)
    s = call(client, access, "send_suggestion", draft_id=r["structuredContent"]["draft_id"])
    assert s["isError"] and "account page" in text(s)


def test_nothing_sent_while_the_terms_are_a_draft(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    app = create_contribute_app(index, config(tmp_path, accepting=False), CHECKER, http)
    with TestClient(app, base_url=PUBLIC) as c:
        ready(c, fake)
        access = connect(c, fake)[1]["access_token"]
        d = draft(c, access)["structuredContent"]["draft_id"]
        r = call(c, access, "send_suggestion", draft_id=d)
        assert r["isError"] and "isn't open" in text(r) and fake.issues == []


def test_my_account(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    elicit_round(client, access, "send_suggestion", d, {"action": "accept", "content": {"send": True}})
    r = call(client, access, "my_account")
    s = r["structuredContent"]
    assert s["name"] == "Bea of the Fens" and s["terms_agreed"] and s["sent_last_day"] == 1 and s["limit"] == 3
    assert s["requests"][0]["url"] == f"https://github.test/{REPO}/issues/100"
    assert "bea" not in json.dumps(s).lower().replace("bea of the fens", "")  # no email address


def test_day_total_metric(client, access, fake):
    d = draft(client, access)["structuredContent"]["draft_id"]
    elicit_round(client, access, "send_suggestion", d, {"action": "accept", "content": {"send": True}})
    assert REGISTRY.get_sample_value("chat_requests_day_total") == 1
    assert REGISTRY.get_sample_value("chat_requests_day_limit") == 200


# --- the request's changes from a checked draft --------------------------------------------


def test_markdown_fields_follow_the_source_map():
    assert markdown_field("life-points", 1) == "life-points"
    assert markdown_field("life-points", 2) == "life-points~2"
    assert markdown_field(None, 1) == ""


def test_renamed_markdown_heading_travels_in_the_request():
    ref = next(
        r for r, rec in CHECKER.map.items()
        if rec["renameable"] and any("section" in p and p["file"].endswith(".md") for p in rec["parts"])
    )
    ed = CHECKER.editable_parts(ref)
    p = next(p for p in ed.parts if p.renameable)
    checked = CHECKER.apply(ref, [{"part": p.index, "heading": "A Made-up Name"}])
    assert checked.ok, checked.errors
    (c,) = changes_of(ed, checked)
    assert c.file.endswith(".md") and c.heading_after == "A Made-up Name" and c.heading_before == p.heading
    assert c.field == markdown_field(p.section, p.n)


# --- configuration ------------------------------------------------------------------------


def test_github_app_config_from_env(tmp_path):
    env = {
        "PUBLIC_URL": "https://rules.example.test",
        "SESSION_SECRET": "z" * 32,
        "GOOGLE_CLIENT_ID": "id",
        "GOOGLE_CLIENT_SECRET": "secret",
    }
    assert not ContributeConfig.from_env(env).filing
    key = tmp_path / "app.pem"
    key.write_text(APP_PEM)
    c = ContributeConfig.from_env({**env, "GITHUB_APP_ID": "1", "GITHUB_APP_INSTALLATION_ID": "2", "GITHUB_APP_PRIVATE_KEY_PATH": str(key)})
    assert c.filing and c.github_app_private_key.startswith("-----BEGIN PRIVATE KEY-----")
    one_line = APP_PEM.strip().replace("\n", "\\n")
    c = ContributeConfig.from_env({**env, "GITHUB_APP_ID": "1", "GITHUB_APP_INSTALLATION_ID": "2", "GITHUB_APP_PRIVATE_KEY": one_line})
    assert c.github_app_private_key == APP_PEM.strip() + "\n"
    with pytest.raises(ValueError, match="go together"):
        ContributeConfig.from_env({**env, "GITHUB_APP_ID": "1"})


def test_bad_app_key_fails_at_start(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    with pytest.raises(ValueError, match="PRIVATE_KEY"):
        create_contribute_app(index, config(tmp_path, github_app_private_key="not a key"), CHECKER, http)


def test_redirect_uri_rules():
    assert oauth.redirect_uri_allowed("https://claude.ai/api/mcp/auth_callback")
    assert oauth.redirect_uri_allowed("http://127.0.0.5:9000/cb")
    assert not oauth.redirect_uri_allowed("http://10.0.0.1/cb")
    assert not oauth.redirect_uri_allowed("https://assistant.test/cb#x")
    assert oauth.same_resource("https://testserver/contribute/mcp/", "https://testserver/contribute/mcp")
    assert not oauth.same_resource("https://testserver/mcp", "https://testserver/contribute/mcp")
