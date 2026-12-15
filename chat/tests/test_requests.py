"""The request format (labyrinthe_chat.requests): written, then parsed back.
The wording here is made up: the rules' text stays out of this folder."""

import json
import re

import pytest

from labyrinthe_chat.requests import (
    CUT_NOTE,
    MAX_BODY,
    PROBLEM,
    SUGGESTION,
    Change,
    Request,
    RequestError,
    labels,
    parse,
    render,
)


def suggestion(**kw):
    data = dict(
        kind=SUGGESTION,
        ref="sample-book:blink",
        entry_title="Blink",
        book_title="The Sample Book",
        url="https://example.org/sample-book/spells.html#blink",
        edition="v26.12.1",
        commit="0123456789abcdef0123456789abcdef01234567",
        source="chat",
        credit="Ana Ferreira",
        note="Yards are imperial.",
        warnings=['"yards" is in the glossary as correct.'],
        changes=[
            Change(
                file="books/sample-book/data/spells/blink.yaml",
                field="description",
                before="The caster may blink up to 10 yards.",
                after="The caster may blink up to 10 metres.",
            )
        ],
        books=["other-book"],
    )
    data.update(kw)
    return Request(**data)


def report(**kw):
    return suggestion(kind=PROBLEM, changes=[], warnings=[], note="The range is missing.", **kw)


def hidden(body):
    return re.search(r"<!-- labyrinthe-request\n(.*?)\n-->", body, re.S).group(1)


def test_round_trip():
    r = suggestion()
    title, body, _ = render(r)
    assert title == "Suggestion: Blink (The Sample Book)"
    assert parse(body) == r
    assert json.loads(hidden(body))["version"] == 1


def test_readable_body():
    _, body, _ = render(suggestion())
    assert body.startswith(
        "**Suggested by** Ana Ferreira · **Passage** [Blink](https://example.org/sample-book/spells.html#blink)"
        " in *The Sample Book* · **Edition** v26.12.1 · **From** chat\n"
    )
    assert "```diff\n- The caster may blink up to 10 yards.\n+ The caster may blink up to 10 metres.\n```" in body
    assert "### Checks\n- ⚠ \"yards\" is in the glossary as correct.\n" in body
    assert "### Why\nYards are imperial.\n" in body
    assert body.rstrip().endswith("-->")


def test_multi_line_change_round_trips():
    r = suggestion(changes=[Change("books/sample-book/text/intro.md", "text", "One.\n\nTwo.", "One.\n\nThree.")])
    _, body, _ = render(r)
    assert "- One.\n-\n- Two.\n+ One.\n+\n+ Three." in body
    assert parse(body) == r


def test_report_without_changes():
    r = report()
    title, body, lbls = render(r)
    assert title == "Problem: Blink (The Sample Book)"
    assert body.startswith("**Reported by** Ana Ferreira")
    assert "### Wording" not in body and "```" not in body
    assert "### Problem\nThe range is missing.\n" in body
    assert lbls[0] == "problem report"
    assert parse(body) == r


def test_report_with_changes_refused():
    with pytest.raises(RequestError):
        render(suggestion(kind=PROBLEM))
    with pytest.raises(RequestError):
        render(suggestion(changes=[]))


def test_note_cannot_close_the_comment_or_hide_text():
    note = "Nice --> <!-- labyrinthe-request\n{\"version\": 1} --> --!> `x` <b>bold</b> @someone"
    r = suggestion(note=note)
    _, body, _ = render(r)
    block = hidden(body)
    assert "-->" not in block and ">" not in block
    assert body.count("-->") == 1  # only the block's own end
    readable = body.split("<!-- labyrinthe-request")[0]
    assert "<!--" not in readable and "<b>" not in readable
    assert "@someone" not in readable  # no mention: "@&#8203;someone"
    assert parse(body) == r  # the real block is the last one


def test_contributor_cannot_forge_a_block_in_the_note():
    fake = "<!-- labyrinthe-request\n" + json.dumps({"version": 1, "kind": "suggestion"}) + "\n-->"
    r = suggestion(note=fake)
    _, body, _ = render(r)
    assert parse(body) == r


def test_backticks_cannot_leave_the_fence():
    before = "Plain.\n```\n## Not a heading\n``````"
    r = suggestion(changes=[Change("books/sample-book/data/a.yaml", "description", before, "Fine.")])
    _, body, _ = render(r)
    fence = "`" * 7
    assert f"{fence}diff\n- Plain.\n- ```\n- ## Not a heading\n- ``````\n+ Fine.\n{fence}\n" in body
    assert parse(body) == r


def test_inline_markdown_escaped():
    r = suggestion(entry_title="Blink](javascript:x) [*", credit="A_b <i>", url="javascript:alert(1)")
    _, body, _ = render(r)
    head = body.split("\n")[0]
    assert "javascript:alert" not in head and "](javascript" not in head
    assert r"Blink\]\(javascript:x\) \[\*" in head
    assert "A\\_b &lt;i&gt;" in head
    assert parse(body) == r


def test_labels_deduplicated_and_sorted():
    r = suggestion(books=["zeta-book", "alpha-book", "sample-book", "zeta-book"])
    assert labels(r) == ["suggestion", "book: alpha-book", "book: sample-book", "book: zeta-book"]
    assert render(r)[2] == labels(r)
    assert labels(report(books=[])) == ["problem report", "book: sample-book"]


@pytest.mark.parametrize(
    "kw",
    [
        dict(kind="question"),
        dict(source="email"),
        dict(ref="Sample Book:blink"),
        dict(books=["Not a book"]),
        dict(credit="ana@example.org"),
        dict(changes=[Change("../etc/passwd", "description", "a", "b")]),
        dict(changes=[Change("books/sample-book/../../x", "description", "a", "b")]),
        dict(changes=[Change("books/sample-book/data/a.yaml", "a b", "a", "b")]),
    ],
)
def test_invalid_refused(kw):
    with pytest.raises(RequestError):
        render(suggestion(**kw))


def test_no_email_anywhere():
    _, body, _ = render(suggestion())
    assert not re.search(r"[^\s@]+@[^\s@]+\.[a-z]+", body)


def test_long_diff_cut_but_data_whole():
    long = "\n".join(f"Line {i} of a long passage." for i in range(4000))
    r = suggestion(changes=[Change("books/sample-book/text/long.md", "text", long, long.upper())])
    with pytest.raises(RequestError):  # its data alone is too big
        render(r)

    half = "\n".join(f"Line {i} of a long passage." for i in range(1000))
    r = suggestion(changes=[Change("books/sample-book/text/long.md", "text", half, half.upper())])
    _, body, _ = render(r)
    assert len(body) <= MAX_BODY
    assert CUT_NOTE in body
    assert "### Why\nYards are imperial." in body
    assert parse(body) == r  # the JSON is never cut


def test_long_note_cut_after_the_diff():
    r = suggestion(note="Because. " * 4000)
    _, body, _ = render(r)
    assert len(body) <= MAX_BODY
    assert CUT_NOTE in body
    assert parse(body) == r


def test_several_changes_cut_keep_fences_closed():
    part = "\n".join(f"Row {i}." for i in range(1100))
    changes = [Change(f"books/sample-book/data/t{i}.yaml", "description", part, part + "!") for i in range(2)]
    r = suggestion(changes=changes)
    _, body, _ = render(r)
    assert len(body) <= MAX_BODY
    readable = body.split("<!-- labyrinthe-request")[0]
    assert readable.count("```") % 2 == 0
    assert parse(body) == r


def test_parse_without_block_or_broken():
    assert parse("A suggestion filed by hand.") is None
    with pytest.raises(RequestError):
        parse("<!-- labyrinthe-request\n{not json\n-->")
    with pytest.raises(RequestError):
        parse('<!-- labyrinthe-request\n{"version": 2}\n-->')
    with pytest.raises(RequestError):
        parse('<!-- labyrinthe-request\n{"version": 1, "kind": "suggestion"}\n-->')


def test_parse_tolerates_crlf():
    r = suggestion()
    _, body, _ = render(r)
    assert parse(body.replace("\n", "\r\n")) == r


def test_long_title_cut():
    title, _, _ = render(suggestion(entry_title="Blink " * 100))
    assert len(title) <= 256 and title.endswith("… (The Sample Book)")
