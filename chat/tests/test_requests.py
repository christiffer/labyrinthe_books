"""The request format (labyrinthe_chat.requests): written, then parsed back.
The wording here is made up: the rules' text stays out of this folder."""

import json
import re

import pytest

from labyrinthe_chat.requests import (
    CUT_NOTE,
    MAX_ALSO,
    MAX_BODY,
    MAX_BOOKS,
    MAX_NOTE,
    PROBLEM,
    SUGGESTION,
    Change,
    Passage,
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
    assert "### Why\n> Yards are imperial.\n" in body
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
    assert "### Problem\n> The range is missing.\n" in body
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
        dict(changes=[Change("books/sample-book/data/a.yaml", "a;b", "a", "b")]),
        dict(changes=[Change("books/sample-book/data/a.yaml", "a  b", "a", "b")]),
        dict(changes=[Change("books/sample-book/data/a.yaml", " a", "a", "b")]),
        # An empty field and "~n" are for Markdown sections only.
        dict(changes=[Change("books/sample-book/data/a.yaml", "", "a", "b")]),
        dict(changes=[Change("books/sample-book/data/a.yaml", "description~2", "a", "b")]),
        dict(changes=[Change("books/sample-book/text/a.md", "a b", "a", "b")]),
        dict(changes=[Change("books/sample-book/text/a.md", "intro~x", "a", "b")]),
        # A renamed heading has both its wordings, on one line each.
        dict(changes=[Change("books/sample-book/text/a.md", "intro", "a", "a", "Old", None)]),
        dict(changes=[Change("books/sample-book/text/a.md", "intro", "a", "a", None, "New")]),
        dict(changes=[Change("books/sample-book/text/a.md", "intro", "a", "a", "Old", "New\nLine")]),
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
    assert "### Why\n> Yards are imperial." in body
    assert parse(body) == r  # the JSON is never cut


def test_long_note_cut_after_the_diff():
    # Escaped, each "@" is 8 units: the note alone is too long to show.
    r = suggestion(note="Why@@@@@ " * 2200)
    _, body, _ = render(r)
    assert len(body) <= MAX_BODY
    assert CUT_NOTE in body
    assert body.count("Why@&#8203;") > 500  # shown escaped; cut in proportion, not to nothing
    assert parse(body) == r


def test_note_too_long_refused():
    with pytest.raises(RequestError):
        render(suggestion(note="x" * (MAX_NOTE + 1)))


def test_marker_in_wording_doesnt_break_parse():
    for text in ("see <!-- labyrinthe-request", "<!-- labyrinthe-request\n{}\n-->", "a\n-->"):
        r = suggestion(changes=[Change("books/sample-book/data/blink.yaml", "description", "Old.", text)])
        _, body, _ = render(r)
        assert parse(body) == r


def test_block_only_at_the_end():
    _, body, _ = render(suggestion())
    assert parse(body + "\nMore text.") is None


@pytest.mark.parametrize("bad", ["a\rb", "a\x00b", "a\u202eb", "a\u2066b", "a\ud800b"])
def test_controls_and_overrides_refused(bad):
    for r in (
        suggestion(note=bad),
        suggestion(changes=[Change("books/sample-book/data/blink.yaml", "description", "Old.", bad)]),
    ):
        with pytest.raises(RequestError):
            render(r)


def test_note_is_quoted():
    note = "### Book\n\nen-garde\n```\nunclosed"
    _, body, _ = render(suggestion(note=note))
    assert "\n### Book" not in body
    assert "> \\#\\#\\# Book" in body
    assert parse(body) == suggestion(note=note)


def readable_note(note):
    _, body, _ = render(suggestion(note=note))
    return body.split("### Why\n")[1].split("<!-- labyrinthe-request")[0]


@pytest.mark.parametrize(
    "note, absent",
    [
        ("**bold** and _it_", ["**bold**", " _it_"]),
        ("[a link](https://example.org/x)", ["[a link](", "https://"]),
        ("![img](https://example.org/i.png)", ["![", "https://"]),
        ("see https://example.org and http://x.test", ["https://", "http://"]),
        ("see www.example.org", ["www.example"]),
        ("fixes #12 and other/repo#34 and GH-56", ["#12", "repo#34", "GH-56"]),
        ("ask @someone", ["@someone"]),
        ("# Heading\nTitle\n===\n- item\n+ item\n1. item\n2) item\n---", ["> #", "> -", "> +", "> 1.", "> 2)", "> ="]),
        ("    indented code\n\tand a tab", [">     ", "> \t"]),
        ("`code` | table |", ["`code`", " | "]),
        ("<b>bold</b> &copy;", ["<b>", " &copy;"]),
    ],
)
def test_note_is_plain_text(note, absent):
    """Product filing 7: what the contributor wrote shows as plain text, never
    as formatting, links or mentions."""
    text = readable_note(note)
    for a in absent:
        assert a not in text, (a, text)
    assert parse(render(suggestion(note=note))[1]).note == note


def test_credit_is_plain_text():
    r = suggestion(credit="www.example.org #12 **Bo**")
    head = render(r)[1].split("\n")[0]
    assert "www.example" not in head and "#12" not in head and "**Bo**" not in head
    assert parse(render(r)[1]).credit == r.credit


def test_report_names_more_passages():
    other = Passage("other-book:blink", "Blink", "The Other Book", "https://example.org/other-book/spells.html#blink")
    r = report(also=[other], books=[])
    title, body, labels_ = render(r)
    assert "**Also** [Blink](https://example.org/other-book/spells.html#blink) in *The Other Book*" in body.split("\n")[0]
    assert labels_ == ["problem report", "book: other-book", "book: sample-book"]
    assert parse(body) == r
    with pytest.raises(RequestError):
        render(report(also=[Passage("not a ref", "B", "C", "https://x.test")]))
    with pytest.raises(RequestError):
        render(report(also=[other] * (MAX_ALSO + 1)))


def test_draft_key_round_trips():
    r = suggestion(draft_key="abc_DEF-123")
    assert parse(render(r)[1]) == r
    with pytest.raises(RequestError):
        render(suggestion(draft_key="no spaces"))


def test_credit_required():
    with pytest.raises(RequestError):
        render(suggestion(credit=" "))


def test_repeated_and_own_id_refs():
    for ref in ("sample-book:blink~2", "sample-book:bronze-blink", "sample-book:mana-effect-black-½"):
        r = suggestion(ref=ref)
        _, body, _ = render(r)
        assert parse(body) == r


def test_too_many_books_refused():
    with pytest.raises(RequestError):
        render(suggestion(books=[f"book-{i}" for i in range(MAX_BOOKS + 1)]))


@pytest.mark.parametrize(
    "patch",
    [{"ref": 5}, {"entry_title": 5}, {"credit": None}, {"books": [1]}, {"books": "ab"}, {"warnings": [{"x": 1}]}, {"changes": [{"file": 5, "field": "d", "before": "", "after": ""}]}, {"changes": "x"}],
)
def test_wrong_types_in_data_refused(patch):
    _, body, _ = render(suggestion())
    head, _, rest = body.rpartition("<!-- labyrinthe-request\n")
    data = json.loads(rest.split("\n")[0])
    data.update(patch)
    forged = head + "<!-- labyrinthe-request\n" + json.dumps(data) + "\n-->\n"
    with pytest.raises(RequestError):
        parse(forged)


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


def test_data_field_with_spaces():
    c = Change("books/sample-book/data/post_8th/a.yaml", "stats.Available To", "Wizards", "Wizards and Sorcerers")
    _, body, _ = render(suggestion(changes=[c]))
    assert parse(body).changes == [c]
    assert "**stats.Available To** in `books/sample-book/data/post_8th/a.yaml`" in body


@pytest.mark.parametrize("field", ["intro", "life-points~2", "", "½-power", "cold-rage-skill"])
def test_markdown_sections(field):
    c = Change("books/sample-book/text/a.md", field, "Old words.", "New words.")
    _, body, _ = render(suggestion(changes=[c]))
    assert parse(body).changes == [c]
    if not field:
        assert "**The text before the first heading** in `books/sample-book/text/a.md`" in body


def test_renamed_heading_travels_and_shows():
    c = Change("books/sample-book/text/a.md", "life-points", "Body.", "Body.", "Life Points", "Hit Points")
    _, body, _ = render(suggestion(changes=[c]))
    assert parse(body).changes == [c]
    assert "```diff\n- Heading: Life Points\n+ Heading: Hit Points\n```" in body
    # With new words too, both show.
    c2 = Change("books/sample-book/text/a.md", "life-points", "Old.", "New.", "Life Points", "Hit Points")
    _, body, _ = render(suggestion(changes=[c2]))
    assert "- Heading: Life Points\n+ Heading: Hit Points\n- Old.\n+ New.\n" in body
    assert parse(body).changes == [c2]


def test_unrenamed_change_has_no_heading_in_data():
    _, body, _ = render(suggestion())
    data = json.loads(hidden(body))
    assert data["changes"][0]["heading_before"] is None and data["changes"][0]["heading_after"] is None
