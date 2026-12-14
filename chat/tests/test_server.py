"""The chat server against a small, made-up index (tests/fixtures/index/),
which follows scripts/schemas/rules-index-entry.schema.json. The rules'
own text stays out of this folder: it is the Club's, and this is code."""

from pathlib import Path

import pytest
from starlette.testclient import TestClient

from labyrinthe_chat.app import create_app
from labyrinthe_chat.index import RulesIndex, stem, tokens

FIXTURE = Path(__file__).parent / "fixtures" / "index"
HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def index():
    return RulesIndex.load(FIXTURE)


@pytest.fixture(scope="module")
def client(index):
    with TestClient(create_app(index)) as c:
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
        assert r.status_code == 200
        c.headers.update({**HEADERS, "MCP-Protocol-Version": r.json()["result"]["protocolVersion"]})
        c.init = r.json()["result"]
        yield c


def call(client, name, **arguments):
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}})
    assert r.status_code == 200, r.text
    result = r.json()["result"]
    return result["content"][0]["text"], result.get("structuredContent"), result.get("isError", False)


# --- the index ----------------------------------------------------------------


def test_stem():
    assert stem("spells") == "spell"
    assert stem("casting") == "cast"
    assert stem("glass") == "glass"
    assert tokens("The Spells of the Wizards") == ["spell", "wizard"]


def test_resolve(index):
    assert index.resolve("test-grimoire:frobnicate").title == "Frobnicate"
    assert index.resolve("test-grimoire:grey-frobnicate").ref == "test-grimoire:frobnicate"  # an alias
    assert index.resolve("Frobnicate").ref == "test-grimoire:frobnicate"  # a unique title
    assert index.resolve("test-grimoire:Spark (Touch)").ref == "test-grimoire:spark-touch"
    assert index.resolve("Life Points") is None  # two entries share it
    assert index.resolve("nothing") is None


def test_search_ranks_names_first(index):
    refs = [h.entry.ref for h in index.search("spark")]
    assert refs[:2] == ["test-grimoire:spark-touch", "test-grimoire:spark-range"] or refs[:2] == [
        "test-grimoire:spark-range",
        "test-grimoire:spark-touch",
    ]
    assert index.search("wombat")[0].entry.ref == "test-handbook:wombats"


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
    assert [e.ref for e in left_out] == ["test-grimoire:spark-touch", "test-grimoire:spark-range", "test-grimoire:frobnicate"]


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


def test_list_books(client):
    text, data, error = call(client, "list_books")
    assert not error
    assert [b["book"] for b in data["books"]] == ["test-handbook", "test-grimoire"]
    assert "The Test Grimoire" in text


def test_table_of_contents(client):
    text, data, error = call(client, "table_of_contents", book="test-grimoire")
    assert "Grey Spells (`test-grimoire:grey-spells`)" in text
    text, _, error = call(client, "table_of_contents", book="test-grimore")
    assert error and "test-grimoire" in text


def test_search(client):
    text, data, error = call(client, "search", query="frobnicate")
    assert not error
    assert data["results"][0]["ref"] == "test-grimoire:frobnicate"
    assert data["results"][0]["url"].endswith("#frobnicate")
    text, data, error = call(client, "search", query="zzzz")
    assert not error and data["results"] == []


def test_read_entry_in_full_with_citation(client):
    text, data, error = call(client, "read_entry", ref="test-grimoire:frobnicate")
    assert not error
    assert "it lasts an hour" in text  # never cut short
    assert "https://example.org/books/test-grimoire/spells.html#frobnicate" in text
    assert "page 4" in text and "v99.01.1" in text
    assert data["edition"] == "v99.01.1" and data["pdf_page"] == "4"


def test_read_entry_shared_and_refs(client):
    text, data, _ = call(client, "read_entry", ref="test-handbook:wombats")
    assert data["also_in"] == ["test-grimoire"]
    text, data, _ = call(client, "read_entry", ref="test-grimoire:spark-touch")
    assert data["refs_out"] == ["test-grimoire:frobnicate"]


def test_read_entry_ambiguous_title(client):
    text, _, error = call(client, "read_entry", ref="Life Points")
    assert error
    assert "test-grimoire:life-points`" in text and "test-grimoire:life-points~2" in text


def test_read_entry_offers_closest(client):
    text, _, error = call(client, "read_entry", ref="Frobnicat")
    assert error and "test-grimoire:frobnicate" in text


def test_references_to(client):
    text, data, error = call(client, "references_to", ref="test-grimoire:frobnicate")
    assert [r["ref"] for r in data["references"]] == ["test-grimoire:spark-touch"]
    _, data, _ = call(client, "references_to", ref="test-grimoire:grey-frobnicate")  # by alias
    assert [r["ref"] for r in data["references"]] == ["test-grimoire:spark-touch"]


def test_glossary(client):
    text, _, _ = call(client, "glossary")
    assert "wombat" in text


def test_health(client):
    assert client.get("/healthz").text == "ok"
    assert client.get("/readyz").json() == {"edition": "v99.01.1", "commit": "0" * 40, "entries": 9}
