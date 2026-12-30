"""Take-up (#565): scripts/take_up.py against made-up requests and files.
The rules' own text stays out of this folder: it is the Club's, and this is code."""

import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest

from labyrinthe_chat import requests

SCRIPT = Path(__file__).parents[2] / "scripts" / "take_up.py"
spec = importlib.util.spec_from_file_location("take_up", SCRIPT)
take_up = importlib.util.module_from_spec(spec)
sys.modules["take_up"] = take_up
spec.loader.exec_module(take_up)

BOT = "labyrinthe-suggestions[bot]"
SPELL = "books/test-book/data/spells/glow.yaml"
TEXT = "books/test-book/text/intro.md"

YAML_FILE = """\
# yaml-language-server: $schema=../../../lib/schemas/power.schema.json
title: Glow
stats:
  Range: 10 feet
  Level: 3
description: |-
  The caster makes a small light shine from a pebble.

  It lasts until dawn.
"""

MD_FILE = """\
Some words before any heading.

## Getting Started

Roll a die and add your bonus.

## Getting Started

The second section with this heading.
"""


def make_request(changes, credit="Ana Ferreira", kind=requests.SUGGESTION):
    return requests.Request(
        kind=kind, ref="test-book:glow", entry_title="Glow", book_title="Test Book",
        url="https://example.org/test-book/spells.html#glow", edition="v26.12.1", commit="abc123",
        source="chat", credit=credit, changes=[requests.Change(*c) for c in changes],
    )


def issue_for(request, login=BOT, kind="Bot"):
    _, body, _ = requests.render(request)
    return {"user": {"login": login, "type": kind}, "body": body}


def reader(files):
    return lambda path: files.get(path)


# --- The comment -----------------------------------------------------------


@pytest.mark.parametrize("text, into", [
    ("/take-up", None), ("/take-up  \r\n", None), ("/take-up into: #12", 12), ("/take-up into:#7 ", 7),
])
def test_comment(text, into):
    assert take_up.parse_comment(text) == into


@pytest.mark.parametrize("text", [
    "/take-up please", "/take-up into: 12", "/take-up into: #0", "/take-up\n$(rm -rf /)", "/take-upx", "/take-up into: #12 #13",
])
def test_comment_strict(text):
    with pytest.raises(take_up.Refused):
        take_up.parse_comment(text)


# --- Trust -------------------------------------------------------------------


def test_trusted_only_from_the_bot():
    request = make_request([(SPELL, "stats.Range", "10 feet", "10 metres")])
    assert take_up.trusted_request(issue_for(request), BOT).credit == "Ana Ferreira"
    for login, kind in [("labyrinthe-suggestions", "User"), ("someone", "User"), ("other-app[bot]", "Bot"), (BOT, "User")]:
        with pytest.raises(take_up.Refused, match="Only requests sent through Suggestions"):
            take_up.trusted_request(issue_for(request, login, kind), BOT)


def test_gh_author_form():
    assert take_up.from_bot({"author": {"login": "app/labyrinthe-suggestions", "is_bot": True}}, BOT)
    assert not take_up.from_bot({"author": {"login": "app/labyrinthe-suggestions", "is_bot": False}}, BOT)
    assert not take_up.from_bot({"author": {"login": "labyrinthe-suggestions", "is_bot": False}}, BOT)
    assert not take_up.from_bot({}, BOT)


def test_no_block_or_a_report():
    with pytest.raises(take_up.Refused, match="no request data"):
        take_up.trusted_request({"user": {"login": BOT, "type": "Bot"}, "body": "Hello"}, BOT)
    report = make_request([], kind=requests.PROBLEM)
    with pytest.raises(take_up.Refused, match="problem report"):
        take_up.trusted_request(issue_for(report), BOT)


# --- Which files -------------------------------------------------------------


@pytest.mark.parametrize("path", [
    "books/test-book/chapters/spells.typ", "books/lib/components.typ", "books/lib/data/x.yaml",
    "books/test-book/main.typ", "books/test-book/book.yaml", "books/test-book/data/../../lib/x.yaml",
])
def test_refuses_other_files(path):
    request = make_request([(SPELL, "stats.Range", "10 feet", "10 metres"), (path, "description", "a", "b")])
    with pytest.raises(take_up.Refused, match="none of it is taken up"):
        take_up.apply_request(request, reader({SPELL: YAML_FILE}))


def test_refuses_what_the_source_map_does_not_name():
    sources = {"test-book:glow": {"parts": [{"file": SPELL, "field": "description"}, {"file": TEXT, "section": None}, {"file": TEXT, "section": "getting-started", "n": 2}]}}
    parts = take_up.allowed_parts(sources)
    assert parts == {(SPELL, "description"), (TEXT, ""), (TEXT, "getting-started~2")}
    request = make_request([(SPELL, "stats.Range", "10 feet", "10 metres")])
    with pytest.raises(take_up.Refused, match="source map"):
        take_up.apply_request(request, reader({SPELL: YAML_FILE}), parts)


# --- Applying ----------------------------------------------------------------


def test_applies_when_main_is_as_read():
    request = make_request([
        (SPELL, "stats.Range", "10 feet", "10 metres"),
        (SPELL, "description", "The caster makes a small light shine from a pebble.\n\nIt lasts until dawn.",
         "The caster makes a small light shine from a stone.\n\nIt lasts until dawn."),
        (SPELL, "stats.Level", "3", "4"),
    ])
    result = take_up.apply_request(request, reader({SPELL: YAML_FILE}))
    assert not result.conflicts and len(result.applied) == 3
    new = result.files[SPELL]
    assert "Range: 10 metres\n" in new and "Level: 4\n" in new
    assert "description: |-\n  The caster makes a small light shine from a stone.\n\n  It lasts until dawn.\n" in new
    assert new.splitlines()[0] == YAML_FILE.splitlines()[0]


def test_merges_words_main_changed_elsewhere():
    main = YAML_FILE.replace("small light", "faint light")
    request = make_request([(SPELL, "description",
                             "The caster makes a small light shine from a pebble.\n\nIt lasts until dawn.",
                             "The caster makes a small light shine from a stone.\n\nIt lasts until dawn.")])
    result = take_up.apply_request(request, reader({SPELL: main}))
    assert result.merged == [f"{SPELL}#description"] and not result.needs_reconciling
    assert "faint light shine from a stone." in result.files[SPELL]


def test_overlap_keeps_main_and_needs_reconciling():
    main = YAML_FILE.replace("from a pebble", "from a crystal")
    request = make_request([
        (SPELL, "description", "The caster makes a small light shine from a pebble.\n\nIt lasts until dawn.",
         "The caster makes a small light shine from a stone.\n\nIt lasts until dawn."),
        (SPELL, "stats.Range", "10 feet", "10 metres"),
    ])
    result = take_up.apply_request(request, reader({SPELL: main}))
    assert result.needs_reconciling and [c.field for c in result.conflicts] == ["description"]
    assert "from a crystal" in result.files[SPELL] and "10 metres" in result.files[SPELL]
    comment = take_up.conflicts_markdown(result)
    assert "Needs reconciling" in comment and "+ The caster makes a small light shine from a stone." in comment
    assert "- The caster makes a small light shine from a crystal." in comment


def test_already_applied_and_gone():
    request = make_request([(SPELL, "stats.Range", "10 feet", "10 metres"), (SPELL, "stats.Gone", "a", "b"),
                            ("books/test-book/data/spells/missing.yaml", "description", "a", "b")])
    result = take_up.apply_request(request, reader({SPELL: YAML_FILE.replace("10 feet", "10 metres")}))
    assert result.unchanged == [f"{SPELL}#stats.Range"] and not result.files
    assert [c.field for c in result.conflicts] == ["stats.Gone", "description"]


def test_a_number_stays_a_number():
    request = make_request([(SPELL, "stats.Level", "3", "three")])
    result = take_up.apply_request(request, reader({SPELL: YAML_FILE}))
    assert result.needs_reconciling and not result.files


def test_markdown_sections():
    request = make_request([
        (TEXT, "getting-started~2", "The second section with this heading.", "The second section, reworded."),
        (TEXT, "", "Some words before any heading.", "Some words before the first heading."),
    ])
    result = take_up.apply_request(request, reader({TEXT: MD_FILE}))
    assert not result.conflicts
    assert result.files[TEXT] == MD_FILE.replace("The second section with this heading.", "The second section, reworded.").replace(
        "before any heading", "before the first heading")


# --- The word merge ----------------------------------------------------------


@pytest.mark.parametrize("base, ours, theirs, merged", [
    ("a b c d", "a B c d", "a b c D", "a B c D"),
    ("a b c d", "a B c d", "a B c d", "a B c d"),
    ("a b c d", "a B c d", "a X c d", None),
    ("a b", "a b c", "x a b", "x a b c"),
    ("a b c", "a c", "a b X", "a X"),
    ("one two", "one two", "one three", "one three"),
    ("a b", "a Q b", "a R b", None),  # two insertions at one place
])
def test_merge3(base, ours, theirs, merged):
    assert take_up.merge3(base, ours, theirs) == merged


# --- The pull request and the credit -------------------------------------------


def test_pr_body_escapes_the_name():
    request = make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="*Ana* @someone <b>")
    body = take_up.pr_body(42, request, take_up.Result())
    assert body.startswith("Closes #42\n")
    assert "\\*Ana\\* @&#8203;someone &lt;b&gt;" in body and "<b>" not in body
    linky = make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="www.example.com #3")
    assert "www.example" not in take_up.pr_addition(42, linky, take_up.Result())
    assert "#3" not in take_up.pr_body(42, linky, take_up.Result()).replace("\\", "")


@pytest.mark.parametrize("name, gone", [
    ("https://evil.example/x", "https://"),
    ("see www.example.com", "www."),
    ("fixes #12", "#12"),
    ("owner/repo#7", "#7"),
    ("GH-12", "GH-12"),
    ("deadbeef1", "deadbeef1"),
    ("ana@example.com", "@example"),
])
def test_credit_names_never_link(name, gone):
    shown = take_up.credit_name(name)
    assert gone not in shown.replace("\\", "")
    assert shown.replace(take_up.ZWSP, "").replace("&#8203;", "").replace("\\", "") == name


def test_credits_for_release_notes():
    a = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Ana"))
    b = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Ben_Smith"))
    gh_b = {"author": {"login": "app/labyrinthe-suggestions", "is_bot": True}, "body": b["body"]}
    forged = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Mallory"), "mallory", "User")
    broken = {"user": {"login": BOT, "type": "Bot"}, "body": "<!-- labyrinthe-request\n{not json\n-->"}
    found = take_up.credits([a, forged, gh_b, a, broken], BOT)
    assert found == [(requests.SUGGESTION, "Ana"), (requests.SUGGESTION, "Ben_Smith")]
    assert take_up.credit_phrase(found) == "suggested by Ana and Ben\\_Smith"
    assert take_up.credit_line(["A", "B", "C"]) == "A, B and C"
    assert take_up.credit_phrase([]) == ""


def test_reports_are_credited_as_reported():
    report = issue_for(make_request([], credit="Cy", kind=requests.PROBLEM))
    suggestion = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Ana"))
    assert take_up.credit_phrase(take_up.credits([report], BOT)) == "reported by Cy"
    assert take_up.credit_phrase(take_up.credits([report, suggestion], BOT)) == "suggested by Ana, reported by Cy"


def test_cli_credit(monkeypatch, capsys):
    a = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Ana"))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps([a])))
    assert take_up.main(["--bot", BOT, "credit"]) == 0
    assert capsys.readouterr().out == "suggested by Ana\n"
    b = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")], credit="Ben"))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(a, indent=2) + "\n" + json.dumps(b) + "\n"))
    assert take_up.main(["--bot", BOT, "credit"]) == 0
    assert capsys.readouterr().out == "suggested by Ana and Ben\n"
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert take_up.main(["--bot", BOT, "credit"]) == 0
    assert capsys.readouterr().out == "\n"


# --- Edits to the issue ------------------------------------------------------

BOT_ACTOR = {"login": "labyrinthe-suggestions", "__typename": "Bot"}


def edits(last=None, editors=()):
    return {"data": {"repository": {"issue": {
        "lastEditedAt": "2026-12-01T00:00:00Z" if last else None, "editor": last,
        "userContentEdits": {"totalCount": len(editors), "nodes": [{"editor": e} for e in editors]},
    }}}}


def test_unedited_or_edited_by_the_bot():
    take_up.check_edits(edits(), BOT)
    take_up.check_edits(edits(BOT_ACTOR, [BOT_ACTOR, BOT_ACTOR]), BOT)
    take_up.check_edits(edits({"login": BOT, "__typename": "Bot"}, [BOT_ACTOR]), BOT)


@pytest.mark.parametrize("e", [
    edits({"login": "someone", "__typename": "User"}, [BOT_ACTOR]),
    edits(BOT_ACTOR, [BOT_ACTOR, {"login": "someone", "__typename": "User"}]),
    edits(BOT_ACTOR, [{"login": "other-app", "__typename": "Bot"}]),
    edits({"login": "labyrinthe-suggestions", "__typename": "User"}, []),
    edits(None, [None]),  # a deleted account
])
def test_edited_by_anyone_else(e):
    with pytest.raises(take_up.Refused, match="edited"):
        take_up.check_edits(e, BOT)


def test_edits_unknown_or_not_all_seen():
    with pytest.raises(take_up.Refused, match="can't be told"):
        take_up.check_edits({"data": {"repository": {"issue": None}}}, BOT)
    e = edits(BOT_ACTOR, [BOT_ACTOR])
    e["data"]["repository"]["issue"]["userContentEdits"]["totalCount"] = 200
    with pytest.raises(take_up.Refused, match="edited"):
        take_up.check_edits(e, BOT)


def test_trusted_request_checks_edits():
    issue = issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")]))
    assert take_up.trusted_request(issue, BOT, edits()).credit == "Ana Ferreira"
    with pytest.raises(take_up.Refused, match="edited"):
        take_up.trusted_request(issue, BOT, edits({"login": "someone", "__typename": "User"}))


# --- Tidying -----------------------------------------------------------------


@pytest.mark.parametrize("text, tidied", [
    ("a  \nb\t\n\n\n", "a\nb\n"), ("a", "a\n"), ("", ""), ("\n\n", ""), ("a \r\nb", "a\r\nb\n"),
])
def test_tidy(text, tidied):
    assert take_up.tidy(text) == tidied


# --- The command line ----------------------------------------------------------


def test_cli_request_then_apply(tmp_path, capsys):
    (tmp_path / "root" / "books/test-book/data/spells").mkdir(parents=True)
    (tmp_path / "root" / SPELL).write_text(YAML_FILE, encoding="utf-8")
    (tmp_path / "issue.json").write_text(json.dumps(issue_for(make_request([(SPELL, "stats.Range", "10 feet", "10 metres")]))))
    (tmp_path / "edits.json").write_text(json.dumps(edits()))
    assert take_up.main(["--bot", BOT, "request", "--issue", str(tmp_path / "issue.json"), "--edits", str(tmp_path / "edits.json")]) == 0
    (tmp_path / "request.json").write_text(capsys.readouterr().out)
    assert take_up.main(["--bot", BOT, "apply", "--request", str(tmp_path / "request.json"), "--number", "9",
                         "--root", str(tmp_path / "root"), "--out", str(tmp_path / "out")]) == 0
    assert "10 metres" in (tmp_path / "root" / SPELL).read_text()
    assert json.loads((tmp_path / "out/result.json").read_text())["changed"] == [SPELL]
    assert (tmp_path / "out/body.md").read_text().startswith("Closes #9\n\nSuggested by Ana Ferreira.")
    capsys.readouterr()
    (tmp_path / "edits.json").write_text(json.dumps(edits({"login": "someone", "__typename": "User"})))
    assert take_up.main(["--bot", BOT, "request", "--issue", str(tmp_path / "issue.json"), "--edits", str(tmp_path / "edits.json")]) == 3
    assert "edited" in capsys.readouterr().err


def test_cli_apply_refuses_a_report(tmp_path, capsys):
    from dataclasses import asdict
    (tmp_path / "request.json").write_text(json.dumps(asdict(make_request([], kind=requests.PROBLEM))))
    assert take_up.main(["--bot", BOT, "apply", "--request", str(tmp_path / "request.json"), "--number", "9", "--root", str(tmp_path),
                         "--out", str(tmp_path / "refused")]) == 3
    assert "problem report" in capsys.readouterr().err
    assert (tmp_path / "refused/refused.txt").read_text().startswith("This is a problem report")
