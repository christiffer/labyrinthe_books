"""The contribute mode's test mode (DEV_NO_AUTH=1, contribute/dev.py): sign-in
without Google, /contribute/mcp without a token, filing written to files,
the refusals that keep it off any public server, and the banner. Every
person, name and wording here is made up; the books' sources are the
fixture's."""

import asyncio
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from starlette.testclient import TestClient

from labyrinthe_chat import requests as rq
from labyrinthe_chat.app import bind_host
from labyrinthe_chat.contribute import accounts, dev
from labyrinthe_chat.contribute.web import ContributeConfig, create_contribute_app
from test_contribute import CHECKER, FIXTURE, csrf_of, make_config
from test_contribute_mcp import APP_ID, APP_PEM, INSTALLATION, LEGACY, MODERN, FakeGitHub
from test_suggest_page import check, send

LOCAL = "http://localhost:8001"
SPARK = "/contribute/suggest?ref=test-grimoire:spark-touch&edition=v99.01.1"
DEPLOY = Path(__file__).parent.parent / "deploy"


@pytest.fixture(scope="module")
def index():
    from labyrinthe_chat.index import RulesIndex

    return RulesIndex.load(FIXTURE)


def dev_config(tmp_path, **kw):
    return ContributeConfig(
        **{
            "public_url": LOCAL,
            "session_secret": "d" * 40,
            "google_client_id": "",
            "google_client_secret": "",
            "db_path": str(tmp_path / "contribute.sqlite"),
            "cookie_secure": False,
            "accepting": True,
            "dev_no_auth": True,
            "dev_filed_dir": str(tmp_path / "filed"),
            **kw,
        }
    )


@pytest.fixture
def fake():
    return FakeGitHub()


@pytest.fixture
def app(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    return create_contribute_app(index, dev_config(tmp_path), CHECKER, http)


@pytest.fixture
def client(app):
    with TestClient(app, base_url=LOCAL) as c:
        yield c


def dev_sign_in(client, email="dev@localhost", next_url=None, name="", agree=False):
    page = client.get("/contribute/signin", params={"next": next_url} if next_url else {})
    assert page.status_code == 200 and "Sign in as" in page.text
    nxt = re.search(r'name="next" value="([^"]*)"', page.text).group(1)
    data = {"csrf": csrf_of(page.text), "email": email, "name": name, "next": nxt.replace("&amp;", "&")}
    if agree:
        data["agree"] = "yes"
    return client.post("/contribute/signin", data=data, follow_redirects=False)


# --- configuration: only ever on this computer ------------------------------------------


def test_from_env_needs_only_a_local_url(tmp_path):
    c = ContributeConfig.from_env({"DEV_NO_AUTH": "1", "PUBLIC_URL": LOCAL, "DATA_DIR": str(tmp_path / "data")})
    assert c.dev_no_auth and c.accepting and not c.cookie_secure and not c.filing
    assert len(c.session_secret) >= 32
    assert c.db_path == str(tmp_path / "data" / "contribute.sqlite")
    assert c.dev_filed_dir == str(tmp_path / "data" / "filed")
    # The same secret after a restart, kept in the data folder (only its owner reads it), so
    # sessions and open pages' forms survive; a new folder, a new secret.
    again = ContributeConfig.from_env({"DEV_NO_AUTH": "1", "PUBLIC_URL": LOCAL, "DATA_DIR": str(tmp_path / "data")})
    assert again.session_secret == c.session_secret
    assert (tmp_path / "data" / "session-secret").stat().st_mode & 0o077 == 0
    other = ContributeConfig.from_env({"DEV_NO_AUTH": "1", "PUBLIC_URL": LOCAL, "DATA_DIR": str(tmp_path / "other")})
    assert other.session_secret != c.session_secret
    for url in ("http://127.0.0.1:9000", "http://[::1]:8001", "https://localhost"):
        assert ContributeConfig.from_env({"DEV_NO_AUTH": "1", "PUBLIC_URL": url, "DATA_DIR": str(tmp_path)}).dev_no_auth


@pytest.mark.parametrize(
    "url",
    ["https://rules.example.org", "http://192.168.1.20:8001", "http://localhost.example.org", "http://0.0.0.0:8001", "http://10.0.0.1"],
)
def test_from_env_refuses_it_with_a_public_url(url, tmp_path):
    with pytest.raises(ValueError, match="DEV_NO_AUTH"):
        ContributeConfig.from_env({"DEV_NO_AUTH": "1", "PUBLIC_URL": url, "DATA_DIR": str(tmp_path), "SESSION_SECRET": "x" * 40})
    with pytest.raises(ValueError, match="DEV_NO_AUTH"):
        dev_config(tmp_path, public_url=url, cookie_secure=url.startswith("https"))


def test_without_it_sign_in_is_still_needed(tmp_path):
    with pytest.raises(ValueError, match="SESSION_SECRET"):
        ContributeConfig.from_env({"PUBLIC_URL": LOCAL, "COOKIE_SECURE": "0"})
    with pytest.raises(ValueError, match="GOOGLE_CLIENT_ID"):
        ContributeConfig.from_env({"PUBLIC_URL": LOCAL, "COOKIE_SECURE": "0", "SESSION_SECRET": "x" * 40})


def test_it_listens_on_loopback_only():
    assert bind_host({}, True) == "127.0.0.1"
    assert bind_host({"HOST": "::1"}, True) == "::1"
    assert bind_host({}, False) == "0.0.0.0"
    for host in ("0.0.0.0", "192.168.1.20", "::"):
        with pytest.raises(SystemExit, match="DEV_NO_AUTH"):
            bind_host({"HOST": host}, True)


def test_the_manifests_never_set_it():
    files = [p for p in DEPLOY.rglob("*") if p.is_file()]
    assert files
    for p in files:
        assert "DEV_NO_AUTH" not in p.read_text(encoding="utf-8"), p


# --- sign-in and the admin page -----------------------------------------------------------


def test_dev_sign_in_creates_the_account_and_keeps_next(client, app):
    r = client.get(SPARK, follow_redirects=False)
    assert r.status_code == 303 and urlsplit(r.headers["location"]).path == "/contribute/signin"
    back = parse_qs(urlsplit(r.headers["location"]).query)["next"][0]
    r = dev_sign_in(client, "cass@localhost", back)
    # A new account without a name or terms goes to the account page first.
    assert r.status_code == 303
    assert r.headers["location"].startswith("/contribute/account?") and parse_qs(urlsplit(r.headers["location"]).query)["next"] == [back]
    page = client.get("/contribute/account")
    assert "Signed in as cass@localhost" in page.text
    assert accounts.get(app.contribute.db, app.contribute.dev_account_id).email == "dev@localhost"


def test_dev_sign_in_with_a_name_and_terms_goes_straight_back(client):
    r = dev_sign_in(client, "dot@localhost", SPARK, name="Dot of the Wolds", agree=True)
    assert r.status_code == 303 and r.headers["location"] == SPARK
    assert "Spark (Touch)" in client.get(SPARK).text


def test_dev_sign_in_as_the_default_is_the_mcp_account(client):
    r = dev_sign_in(client)
    assert r.status_code == 303 and r.headers["location"] == "/contribute/account"
    assert "Test Contributor" in client.get("/contribute/account").text


def test_dev_sign_in_refuses_a_forged_form_and_a_bad_name(client):
    client.get("/contribute/signin")
    r = client.post("/contribute/signin", data={"csrf": "forged", "email": "eve@localhost"}, follow_redirects=False)
    assert r.status_code == 403
    r = dev_sign_in(client, "not an email")
    assert r.status_code == 400 and "email-like" in r.text


def test_the_admin_page_takes_any_signed_in_session(client):
    r = client.get("/contribute/admin")
    assert "Sign in (test mode)" in r.text and "Accounts" not in r.text
    assert client.get("/contribute/admin/signin", follow_redirects=False).headers["location"].startswith("/contribute/signin?")
    dev_sign_in(client, "fen@localhost")
    r = client.get("/contribute/admin")
    assert r.status_code == 200 and "<h2>Accounts</h2>" in r.text and "fen@localhost (test mode)" in r.text
    fen = next(a for a in accounts.list_accounts(client.app.contribute.db) if a.account.email == "fen@localhost").account
    r = client.post(
        "/contribute/admin/suspend", data={"csrf": csrf_of(r.text), "account": str(fen.id), "reason": "Testing."}, follow_redirects=False
    )
    assert r.status_code == 303 and accounts.get(client.app.contribute.db, fen.id).suspended


# --- the banner ----------------------------------------------------------------------------


def test_another_loopback_name_is_sent_to_the_public_address(app):
    # uvicorn logs http://127.0.0.1:8001; the forms only take PUBLIC_URL's origin.
    with TestClient(app, base_url="http://127.0.0.1:8001") as c:
        r = c.get("/contribute/suggest", params={"ref": "test-grimoire:spark-touch"}, follow_redirects=False)
        assert r.status_code == 302
        assert r.headers["location"] == LOCAL + "/contribute/suggest?ref=test-grimoire%3Aspark-touch"
        r = c.post("/contribute/signin", data={"csrf": "x"}, follow_redirects=False)
        assert r.status_code == 421 and LOCAL in r.text


def test_signing_in_survives_a_restart(index, fake, tmp_path):
    data = tmp_path / "data"
    env = {"DEV_NO_AUTH": "1", "PUBLIC_URL": LOCAL, "DATA_DIR": str(data)}

    def start():
        http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
        return create_contribute_app(index, ContributeConfig.from_env(env), CHECKER, http)

    with TestClient(start(), base_url=LOCAL) as c:
        assert dev_sign_in(c, name="Restart Tester", agree=True).status_code == 303
        cookies = dict(c.cookies)
    with TestClient(start(), base_url=LOCAL, cookies=cookies) as c:
        page = c.get("/contribute/account")
        assert page.status_code == 200 and "Close the account" in page.text  # signed in


def test_every_page_shows_the_banner(client):
    for path in ("/contribute/account", "/contribute/signin", "/contribute/admin"):
        r = client.get(path)
        assert dev.BANNER_DRY_RUN in r.text, path
        assert r.text.index('class="test-mode"') < r.text.index("<h1>")
        assert int(r.headers["content-length"]) == len(r.content)
    dev_sign_in(client)
    assert dev.BANNER_DRY_RUN in client.get(SPARK).text
    assert ".test-mode" in client.get("/contribute/style.css").text


def test_no_banner_and_no_dev_routes_without_it(index, fake, tmp_path):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    app = create_contribute_app(index, make_config(tmp_path), CHECKER, http)
    with TestClient(app, base_url="https://testserver") as c:
        r = c.get("/contribute/account")
        assert "test-mode" not in r.text and "Sign in with Google" in r.text
        assert c.post("/contribute/signin", data={"email": "eve@localhost"}).status_code == 405
        assert c.get("/contribute/dev/filed/1").status_code == 404
        r = c.post("/contribute/mcp", headers=HEADERS, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
        assert r.status_code == 401


def test_with_the_app_it_files_for_real_and_says_so(index, fake, tmp_path, caplog):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    config = dev_config(
        tmp_path, github_app_id=APP_ID, github_app_installation_id=INSTALLATION, github_app_private_key=APP_PEM, repo="example/rulebooks",
        github_api_url="https://api.github.test",
    )
    with caplog.at_level("WARNING"):
        app = create_contribute_app(index, config, CHECKER, http)
    assert "FILING FOR REAL" in caplog.text
    assert app.contribute.dry_run is None
    with TestClient(app, base_url=LOCAL) as c:
        assert dev.BANNER_FILING in c.get("/contribute/account").text
        result = rpc(c, "initialize", {"protocolVersion": LEGACY, "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        assert "FILED FOR REAL" in result["instructions"]


def test_it_warns_loudly_at_start(index, fake, tmp_path, caplog):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    with caplog.at_level("WARNING"):
        create_contribute_app(index, dev_config(tmp_path), CHECKER, http)
    assert "TEST MODE (DEV_NO_AUTH=1): sign-in is OFF" in caplog.text and "Nothing is sent to GitHub" in caplog.text


# --- /contribute/mcp without a token ---------------------------------------------------------

HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


def rpc(client, method, params=None, version=LEGACY, caps=None):
    params = dict(params or {})
    headers = {**HEADERS, "MCP-Protocol-Version": version}
    if version == MODERN:
        params["_meta"] = {
            "io.modelcontextprotocol/protocolVersion": MODERN,
            "io.modelcontextprotocol/clientCapabilities": caps or {},
        }
        headers["Mcp-Method"] = method
        if "name" in params:
            headers["Mcp-Name"] = params["name"]
    r = client.post("/contribute/mcp", headers=headers, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    assert r.status_code == 200, r.text
    return r.json()["result"]


def tool(client, name, version=LEGACY, caps=None, **arguments):
    return rpc(client, "tools/call", {"name": name, "arguments": arguments}, version, caps)


def draft(client):
    parts = tool(client, "editable_parts", ref="test-grimoire:frobnicate")["structuredContent"]["parts"]
    p = next(p for p in parts if p["label"] == "Description")
    new = "Truly " + p["text"]
    r = tool(client, "draft_suggestion", ref="test-grimoire:frobnicate", changes=[{"part": p["index"], "text": new}], note="Clearer.")
    assert not r.get("isError"), r
    return r["structuredContent"]["draft_id"]


def test_mcp_needs_no_token_and_says_it_is_a_test_server(client):
    result = rpc(client, "initialize", {"protocolVersion": LEGACY, "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    assert "TEST server" in result["instructions"] and "nothing is sent to GitHub" in result["instructions"]
    names = {t["name"] for t in rpc(client, "tools/list")["tools"]}
    assert {"search", "draft_suggestion", "send_suggestion", "my_account"} <= names
    me = tool(client, "my_account")
    assert me["structuredContent"]["name"] == "Test Contributor" and me["structuredContent"]["terms_agreed"]


def test_mcp_sends_after_agreeing_in_chat_and_writes_the_file(client, tmp_path, fake):
    d = draft(client)
    caps = {"elicitation": {"form": {}}}
    first = tool(client, "send_suggestion", MODERN, caps, draft_id=d)
    # Any client is asked in test mode: there is no OAuth client to trust.
    assert first.get("resultType") == "input_required", first
    (key, _), = first["inputRequests"].items()
    r = rpc(
        client,
        "tools/call",
        {
            "name": "send_suggestion",
            "arguments": {"draft_id": d},
            "inputResponses": {key: {"action": "accept", "content": {"send": True}}},
            "requestState": first["requestState"],
        },
        MODERN,
        caps,
    )
    assert not r.get("isError"), r
    assert r["structuredContent"]["issue"] == 1 and r["structuredContent"]["url"] == f"{LOCAL}/contribute/dev/filed/1"
    written = (tmp_path / "filed" / "1.md").read_text()
    assert written.startswith("# Suggestion: Frobnicate (The Test Grimoire)\n\nLabels: suggestion")
    body = written.partition(dev.DryRunGitHub.SEPARATOR)[2]
    req = rq.parse(body.rstrip("\n"))
    assert req.credit == "Test Contributor" and req.note == "Clearer."
    assert fake.issues == []
    served = client.get("/contribute/dev/filed/1")
    assert served.status_code == 200 and served.text == written
    assert client.get("/contribute/dev/filed/2").status_code == 404
    assert client.get("/contribute/dev/filed/..%2F..%2Fetc").status_code == 404


def test_mcp_confirm_link_works_with_the_dev_session(client, tmp_path):
    d = draft(client)
    r = tool(client, "send_suggestion", draft_id=d)
    link = r["structuredContent"]["confirm_url"]
    path = urlsplit(link).path
    assert client.get(path, follow_redirects=False).headers["location"].startswith("/contribute/signin?")
    dev_sign_in(client, next_url=path)
    page = client.get(path)
    assert page.status_code == 200 and "Send this suggestion?" in page.text
    sent = client.post(path, data={"csrf": csrf_of(page.text)})
    assert sent.status_code == 200 and "/contribute/dev/filed/1" in sent.text
    assert (tmp_path / "filed" / "1.md").is_file()


def test_suggest_page_sends_to_a_file(client, tmp_path):
    dev_sign_in(client, "gil@localhost", name="Gil of the Hills", agree=True)
    r = check(client, SPARK, **{"text-1": "Makes a **tiny** spark. See [Frobnicate](#frobnicate)."})
    assert r.status_code == 200 and 'action="/contribute/suggest/send"' in r.text
    r = send(client, r.text)
    assert r.status_code == 200 and "/contribute/dev/filed/1" in r.text
    assert "Gil of the Hills" in (tmp_path / "filed" / "1.md").read_text()


def test_dry_run_finds_a_pending_request(tmp_path):
    async def run():
        g = dev.DryRunGitHub(tmp_path, LOCAL)
        one = await g.create_issue("A", "body one", ["x"])
        two = await g.create_issue("B", "body two", ["x"])
        assert (one.number, two.number) == (1, 2)
        assert (await g.find_issue(0, lambda b: b == "body one")).number == 1
        assert await g.find_issue(0, lambda b: b == "none") is None

    asyncio.run(run())
