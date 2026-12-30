"""The chat server against a small, made-up index (tests/fixtures/index/),
which follows scripts/schemas/rules-index-entry.schema.json. The rules'
own text stays out of this folder: it is the Club's, and this is code."""

import asyncio
import json
import shutil
import threading
import time
from pathlib import Path

import pytest

from labyrinthe_chat.health import index_ready, internal_app
from prometheus_client import REGISTRY
from starlette.testclient import TestClient

from labyrinthe_chat.app import McpGate, create_app
from labyrinthe_chat.index import BOOK_WEIGHT, KINDS, RulesIndex, normal_title, snippet, stem, tokens
from labyrinthe_chat.metrics import OUTCOMES

FIXTURE = Path(__file__).parent / "fixtures" / "index"
HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def index():
    return RulesIndex.load(FIXTURE)


def initialised(c):
    r = c.post(
        "/mcp",
        headers=HEADERS,
        json={
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}},
        },
    )
    assert r.status_code == 200, r.text
    c.headers.update({**HEADERS, "MCP-Protocol-Version": r.json()["result"]["protocolVersion"]})
    c.init = r.json()["result"]
    return c


@pytest.fixture(scope="module")
def client(index):
    with TestClient(create_app(index)) as c:
        yield initialised(c)


def call_raw(client, name, arguments):
    return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}})


def call(client, name, **arguments):
    r = call_raw(client, name, arguments)
    assert r.status_code == 200, r.text
    result = r.json()["result"]
    return result["content"][0]["text"], result.get("structuredContent"), result.get("isError", False)


# --- the index ----------------------------------------------------------------


def calls(tool, outcome):
    return REGISTRY.get_sample_value("chat_tool_calls_total", {"tool": tool, "outcome": outcome})


def test_stem():
    assert stem("spells") == "spell"
    assert stem("casting") == "cast"
    assert stem("glass") == "glass"
    assert tokens("The Spells of the Wizards") == ["spell", "wizard"]
    # Porter2 (Snowball): a word and its inflections share a stem.
    assert stem("cure") == stem("cured") == stem("cures") == stem("curing")


def test_normalise():
    assert normal_title("Assassin\u2019s  Eye") == normal_title("ASSASSIN'S EYE") == "assassin's eye"
    assert tokens("Accurs\u00e9d") == tokens("accursed")
    assert tokens("Nebula\u00efcs") == tokens("nebulaics") and len(tokens("Nebula\u00efcs")) == 1


def test_resolve(index):
    assert index.resolve("test-grimoire:frobnicate").title == "Frobnicate"
    assert index.resolve("test-grimoire:grey-frobnicate").ref == "test-grimoire:frobnicate"  # an alias
    assert index.resolve("Frobnicate").ref == "test-grimoire:frobnicate"  # a unique title
    assert index.resolve("test-grimoire:Spark (Touch)").ref == "test-grimoire:spark-touch"
    assert index.resolve("Life Points") is None  # three entries share it
    assert index.resolve("nothing") is None
    assert index.resolve("accursed").ref == "test-grimoire:accursed"  # accents don't count


def test_resolve_apostrophes(index):
    # Two books print the title with different apostrophes: neither is unique.
    assert index.resolve("Assassin's Eye") is None
    assert index.resolve("Assassin\u2019s Eye") is None
    want = {"test-handbook:assassin-s-eye", "test-grimoire:assassin-s-eye"}
    assert {e.ref for e in index.same_title("Assassin's Eye")} == want
    assert {e.ref for e in index.same_title("assassin\u2019s eye")} == want
    assert index.resolve("test-grimoire:Assassin's Eye").ref == "test-grimoire:assassin-s-eye"


def test_search_ranks_names_first(index):
    # Both titles are "Spark" with a qualifier; the shorter entry wins on BM25.
    refs = [h.entry.ref for h in index.search("spark")]
    assert refs[:2] == ["test-grimoire:spark-range", "test-grimoire:spark-touch"]
    assert index.search("wombat")[0].entry.ref == "test-handbook:wombats"
    assert index.search("frobnicate")[0].entry.ref == "test-grimoire:frobnicate"


def test_search_ties_between_titles(index, monkeypatch):
    # Three entries are called "Life Points": the core rules' comes first,
    # then a book's first entry of the title before its repeat.
    monkeypatch.setitem(BOOK_WEIGHT, "test-handbook", 1.3)
    refs = [h.entry.ref for h in index.search("life points")]
    assert refs[:3] == ["test-handbook:life-points", "test-grimoire:life-points", "test-grimoire:life-points~2"]
    # A shallower heading of the same title wins.
    monkeypatch.setitem(index.entries["test-grimoire:life-points"].__dict__, "level", 2)
    assert index.search("life points")[1].entry.ref == "test-grimoire:life-points"


def test_search_normalises_and_stems(index):
    assert index.search("Accursed")[0].entry.ref == "test-grimoire:accursed"
    assert index.search("nebulaics")[0].entry.ref == "test-grimoire:accursed"
    assert index.search("cure")[0].entry.ref == "test-handbook:mending"


def test_snippet_finds_stemmed_words():
    text = "Filler words. " * 30 + "The wound is Cured at dawn."
    assert "Cured at dawn" in snippet(text, [stem("cure")])
    assert snippet(text, [])[:6] == "Filler"  # no term: the start


def test_search_is_bounded(index):
    # Thousands of words, none in the index: a few milliseconds, not seconds.
    junk = " ".join(f"zq{i}x" for i in range(200_000))
    t = time.perf_counter()
    assert index.search(junk + " wombat") == []  # cut at 1000 characters, before "wombat"
    assert time.perf_counter() - t < 0.5


def test_search_filters(index):
    assert all(h.entry.book == "test-handbook" for h in index.search("wombat", book="test-handbook"))
    assert [h.entry.kind for h in index.search("knack", kind="post-8th-ability")] == ["post-8th-ability"]
    assert index.search("knack", kind="power") == []


def test_full_text_includes_sub_entries(index):
    text, left_out = index.full_text(index.entries["test-grimoire:grey-spells"])
    assert "#### Spark (Touch)" in text and "it lasts an hour" in text
    assert left_out == []


def test_full_text_lists_parts_when_too_long(index, monkeypatch):
    monkeypatch.setattr("labyrinthe_chat.index.FULL_TEXT_LIMIT", 50)
    text, left_out = index.full_text(index.entries["test-grimoire:grey-spells"])
    assert [e.ref for e in left_out] == [
        "test-grimoire:spark-touch",
        "test-grimoire:spark-range",
        "test-grimoire:frobnicate",
        "test-grimoire:accursed",
    ]


def test_read_in_parts(index, monkeypatch):
    monkeypatch.setattr("labyrinthe_chat.index.FULL_TEXT_LIMIT", 120)
    e = index.entries["test-handbook:mending"]
    parts, offset = [], 0
    while offset is not None:
        page = index.read(e, offset)
        assert len(page.text) <= 120
        parts.append(page.text)
        offset = page.next_offset
    assert len(parts) > 2
    assert "".join(parts).replace(" ", "") == e.text.replace(" ", "")


# --- over MCP ------------------------------------------------------------------


def test_initialize_gives_instructions_with_glossary(client):
    assert client.init["serverInfo"]["version"] == "v99.01.1"
    assert "wombat" in client.init["instructions"]
    assert "say so" in client.init["instructions"]


def test_tools_are_read_only(client):
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    tools = r.json()["result"]["tools"]
    assert {t["name"] for t in tools} == {"list_books", "table_of_contents", "search", "read_entry", "references_to", "glossary"}
    assert all(t["annotations"]["readOnlyHint"] for t in tools)
    search = next(t for t in tools if t["name"] == "search")["inputSchema"]["properties"]
    kind = next(x for x in search["kind"]["anyOf"] if x.get("enum"))
    assert sorted(kind["enum"]) == sorted(KINDS)
    assert search["query"]["maxLength"] == 500


def test_list_books(client):
    text, data, error = call(client, "list_books")
    assert not error
    assert [b["book"] for b in data["books"]] == ["test-handbook", "test-grimoire"]
    assert "The Test Grimoire" in text


def test_table_of_contents(client):
    text, data, error = call(client, "table_of_contents", book="test-grimoire")
    assert "Grey Spells (`test-grimoire:grey-spells`): https://example.org/" in text  # links in the text too
    text, _, error = call(client, "table_of_contents", book="test-grimore")
    assert error and "test-grimoire" in text


def test_search(client):
    text, data, error = call(client, "search", query="frobnicate")
    assert not error
    assert data["results"][0]["ref"] == "test-grimoire:frobnicate"
    assert data["results"][0]["url"].endswith("#frobnicate")
    assert data["results"][0]["url"] in text  # for clients that pass on only the text
    text, data, error = call(client, "search", query="zzzz")
    assert not error and data["results"] == []
    assert "Nothing in the rulebooks matches" in text


def test_search_shows_parents(client):
    text, data, _ = call(client, "search", query="life points")
    handbook = next(r for r in data["results"] if r["ref"] == "test-handbook:life-points")
    assert handbook["parent"] == {"ref": "test-handbook:wombats", "title": "Wombats"}
    assert "in Wombats," in text


def test_search_empty_with_filters_names_them(client):
    text, data, error = call(client, "search", query="frobnicate", kind="post-8th-ability")
    assert not error and data["results"] == []
    assert "kind `post-8th-ability`" in text and "without it" in text
    assert "doesn't mean the rule doesn't exist" in text
    text, _, _ = call(client, "search", query="frobnicate", book="test-handbook", kind="class")
    assert "book `test-handbook` and kind `class`" in text and "without them" in text


def test_search_rejects_unknown_kind_and_long_query(client):
    _, _, error = call(client, "search", query="Fire Bolt", kind="spell")
    assert error
    text, _, error = call(client, "search", query="x" * 501)
    assert error and "500" in text
    _, _, error = call(client, "read_entry", ref="x" * 301)
    assert error
    _, _, error = call(client, "table_of_contents", book="x" * 101)
    assert error


def test_search_does_not_echo_long_queries(client):
    q = "zzzz " * 99
    text, _, _ = call(client, "search", query=q)
    assert len(text) < 300


def test_read_entry_in_full_with_citation(client):
    text, data, error = call(client, "read_entry", ref="test-grimoire:frobnicate")
    assert not error
    assert "it lasts an hour" in text  # never cut short
    assert "https://example.org/books/test-grimoire/spells.html#frobnicate" in text
    assert "page 4" in text and "v99.01.1" in text
    assert data["edition"] == "v99.01.1" and data["pdf_page"] == "4"


def test_read_entry_shared_and_refs(client):
    text, data, _ = call(client, "read_entry", ref="test-handbook:wombats")
    assert data["also_in"] == [{"book": "test-grimoire", "ref": "test-grimoire:spells", "pdf_page": "1"}]
    assert "Also printed in *The Test Grimoire*, p. 1 (`test-grimoire:spells`)." in text
    text, data, _ = call(client, "read_entry", ref="test-grimoire:spark-touch")
    assert data["refs_out"] == ["test-grimoire:frobnicate"]


def test_read_entry_ambiguous_title(client):
    text, _, error = call(client, "read_entry", ref="Life Points")
    assert error
    assert "test-grimoire:life-points`" in text and "test-grimoire:life-points~2" in text
    assert "test-handbook:life-points` (heading, in Wombats," in text
    text, _, error = call(client, "read_entry", ref="Assassin's Eye")
    assert error and "test-grimoire:assassin-s-eye" in text and "test-handbook:assassin-s-eye" in text


def test_read_entry_offset(client, monkeypatch):
    monkeypatch.setattr("labyrinthe_chat.index.FULL_TEXT_LIMIT", 120)
    text, data, error = call(client, "read_entry", ref="test-handbook:mending")
    assert not error and data["offset"] == 0 and data["next_offset"]
    assert f"offset {data['next_offset']}" in text and "Continued" in text
    seen = data["text"]
    while data["next_offset"]:
        text, data, _ = call(client, "read_entry", ref="test-handbook:mending", offset=data["next_offset"])
        seen += data["text"]
    assert "the wombat is cured, and it stands up." in seen
    assert data["length"] > 120


def test_read_entry_offers_closest(client):
    text, _, error = call(client, "read_entry", ref="Frobnicat")
    assert error and "test-grimoire:frobnicate" in text


def test_references_to(client):
    text, data, error = call(client, "references_to", ref="test-grimoire:frobnicate")
    assert [r["ref"] for r in data["references"]] == ["test-grimoire:spark-touch"]
    assert data["references"][0]["url"] in text
    _, data, _ = call(client, "references_to", ref="test-grimoire:grey-frobnicate")  # by alias
    assert [r["ref"] for r in data["references"]] == ["test-grimoire:spark-touch"]


def test_glossary(client):
    text, _, _ = call(client, "glossary")
    assert "wombat" in text


def internal_get(ready, path):
    """A GET on the internal port's WSGI app: (status, body)."""
    got = {}
    body = b"".join(internal_app(ready)({"PATH_INFO": path, "REQUEST_METHOD": "GET", "QUERY_STRING": ""}, lambda s, h: got.update(status=s)))
    return int(got["status"].split()[0]), body


def test_health_on_the_internal_port_only(client):
    index = RulesIndex.load(FIXTURE)
    assert internal_get(lambda: index_ready(index), "/healthz") == (200, b"ok")
    status, body = internal_get(lambda: index_ready(index), "/readyz")
    assert status == 200 and json.loads(body) == {"edition": "v99.01.1", "commit": "0" * 40, "entries": 14}
    status, body = internal_get(lambda: index_ready(index), "/metrics")
    assert status == 200 and b"chat_" in body
    # The app's port, which the ingress routes to, serves neither.
    assert client.get("/healthz").status_code == 404
    assert client.get("/readyz").status_code == 404


@pytest.mark.parametrize("empty", ["entries", "edition"])
def test_not_ready_without_entries_or_edition(tmp_path, empty):
    shutil.copytree(FIXTURE, tmp_path, dirs_exist_ok=True)
    if empty == "entries":
        (tmp_path / "entries.jsonl").write_text("")
    else:
        manifest = json.loads((tmp_path / "manifest.json").read_text())
        manifest["edition"] = ""
        (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    index = RulesIndex.load(tmp_path)
    assert internal_get(lambda: index_ready(index), "/readyz")[0] == 503


def test_get_mcp_is_405(client):
    r = client.get("/mcp", headers={"Accept": "text/event-stream"})
    assert r.status_code == 405 and r.headers["allow"] == "POST"


# --- metrics -------------------------------------------------------------------


def test_metrics_exist_from_zero(client):
    for tool in ["search", "read_entry", "list_books", "unknown"]:
        for outcome in OUTCOMES:
            assert calls(tool, outcome) is not None, (tool, outcome)
            assert REGISTRY.get_sample_value(
                "chat_tool_call_duration_seconds_count", {"tool": tool, "outcome": outcome}
            ) is not None


def test_metrics_count_every_call(client):
    before = {k: calls(*k) for k in [("search", "ok"), ("read_entry", "tool_error"), ("search", "invalid_args"), ("unknown", "invalid_args")]}
    call(client, "search", query="wombat")
    call(client, "read_entry", ref="no-such-entry")
    call(client, "search", query="x", kind="spell")  # refused by the SDK
    call(client, "search")  # no query
    call(client, "no_such_tool")
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "search", "arguments": "x"}})
    assert r.status_code in (200, 400)
    assert calls("search", "ok") == before[("search", "ok")] + 1
    assert calls("read_entry", "tool_error") == before[("read_entry", "tool_error")] + 1
    assert calls("search", "invalid_args") == before[("search", "invalid_args")] + 3
    assert calls("unknown", "invalid_args") == before[("unknown", "invalid_args")] + 1


def test_metrics_server_error(index, monkeypatch):
    with TestClient(create_app(index)) as c:
        initialised(c)

        def boom(*a, **k):
            raise RuntimeError("boom")

        monkeypatch.setattr(RulesIndex, "search", boom)
        before = calls("search", "server_error")
        _, _, error = call(c, "search", query="wombat")
        assert error
        assert calls("search", "server_error") == before + 1


# --- Host, Origin and the concurrency cap -----------------------------------------


def test_allowed_hosts_and_origins(index):
    app = create_app(index, allowed_hosts=["rules.example.org", "localhost:*"], allowed_origins=["https://claude.ai"])
    with TestClient(app, base_url="http://rules.example.org") as c:
        initialised(c)
        assert call_raw(c, "glossary", {}).status_code == 200
        assert c.post("/mcp", headers={"Host": "rules.example.org:443"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).status_code == 200
        assert c.post("/mcp", headers={"Host": "localhost:8000"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).status_code == 200
        assert c.post("/mcp", headers={"Origin": "https://claude.ai"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).status_code == 200
        assert c.post("/mcp", headers={"Host": "evil.example"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).status_code == 421
        assert c.post("/mcp", headers={"Origin": "https://evil.example"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).status_code == 403


def test_hosts_only_accepts_any_origin(index):
    with TestClient(create_app(index, allowed_hosts=["rules.example.org"]), base_url="http://rules.example.org") as c:
        initialised(c)
        r = c.post("/mcp", headers={"Origin": "https://claude.ai"}, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        assert r.status_code == 200


def test_concurrency_cap_refuses_at_once():
    release = threading.Event()
    entered = threading.Event()

    async def slow_app(scope, receive, send):
        if scope["type"] != "http":
            return
        await receive()
        entered.set()
        while not release.is_set():
            await asyncio.sleep(0.01)
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})

    gate = McpGate(slow_app, ["search"], max_concurrent=1)
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "search", "arguments": {"query": "x"}}}
    c = TestClient(gate)  # no lifespan: each request runs in a portal of its own
    first = threading.Thread(target=lambda: c.post("/mcp", json=body))
    first.start()
    assert entered.wait(5)
    before = calls("search", "overloaded")
    t = time.perf_counter()
    r = c.post("/mcp", json=body)
    assert r.status_code == 503 and r.headers["retry-after"] == "1"
    assert time.perf_counter() - t < 1
    assert calls("search", "overloaded") == before + 1
    release.set()
    first.join(5)
    assert c.post("/mcp", json=body).status_code == 200
