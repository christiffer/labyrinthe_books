"""Suggestion checks (#562) against made-up sources (tests/fixtures/index/
sources.json and sources/), one test per message. The rules' own text stays
out of this folder: it is the Club's, and this is code."""

import shutil
import time
from pathlib import Path

import pytest

from labyrinthe_chat.checks import MAX_GROWTH, Checker, UnknownTarget, block_kind, markup, parse_glossary

FIXTURE = Path(__file__).parent / "fixtures" / "index"
SRC = FIXTURE / "sources"


@pytest.fixture(scope="module")
def checker():
    return Checker.load(FIXTURE)


def codes(issues):
    return [i.code for i in issues]


def only(issues, code):
    found = [i for i in issues if i.code == code]
    assert len(found) == 1, issues
    return found[0]


# --- editable_parts


def test_editable_parts_of_a_data_file(checker):
    ed = checker.editable_parts("test-grimoire:spark-touch")
    assert [p.label for p in ed.parts] == ["Range", "Description"]
    assert ed.parts[1].text == "Makes a small spark. See [Frobnicate](#frobnicate)."
    assert ed.parts[1].id == "books/test-grimoire/data/spells/spark_touch.yaml#description"
    assert (ed.title, ed.book, ed.layout, ed.renameable, ed.books) == ("Spark (Touch)", "test-grimoire", False, False, ["test-grimoire"])
    assert not any(p.renameable for p in ed.parts)


def test_editable_parts_labels_levels(checker):
    ed = checker.editable_parts("test-grimoire:life-points~2")
    assert [(p.label, p.text) for p in ed.parts] == [("Level 3, Life", "40/20"), ("Level 3", "Warlocks have more.")]


def test_editable_parts_of_a_markdown_section(checker):
    ed = checker.editable_parts("test-handbook:wombats")
    (part,) = ed.parts
    assert (part.label, part.heading, part.text, part.renameable) == ("Wombats", "Wombats", "Wombats are counted, never estimated.", True)
    assert ed.books == ["test-grimoire", "test-handbook"]


def test_editable_parts_of_layout(checker):
    ed = checker.editable_parts("test-grimoire:spells")
    assert ed.layout and ed.parts == []
    assert ed.to_dict()["layout"] is True


def test_unknown_target(checker):
    with pytest.raises(UnknownTarget, match="There is no entry “test-grimoire:nope” in this edition"):
        checker.editable_parts("test-grimoire:nope")
    with pytest.raises(UnknownTarget):
        checker.apply("test-grimoire:nope", [])


# --- apply: the files


def test_apply_keeps_a_block_and_the_rest_of_the_file(checker):
    d = checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobnicates the target, whose wombat count rises by two.\nThe last line matters: it lasts an hour."}])
    assert d.ok and d.warnings == []
    old = (SRC / "books/test-grimoire/data/spells/frobnicate.yaml").read_text()
    assert d.files["books/test-grimoire/data/spells/frobnicate.yaml"] == old.replace("by one", "by two")
    assert "-  Frobnicates the target, whose wombat count rises by one.\n+  Frobnicates the target, whose wombat count rises by two.\n" in d.diff()
    assert [(c.label, c.before, c.after) for c in d.changes] == [
        ("Description", old.split("|-\n")[1].replace("  ", "").rstrip("\n"), "Frobnicates the target, whose wombat count rises by two.\nThe last line matters: it lasts an hour.")
    ]


def test_apply_keeps_plain_and_quoted_values(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": "Range", "text": "30'"}, {"part": "Description", "text": "As Spark (Touch), further away."}])
    assert d.ok, d.errors
    assert d.files["books/test-grimoire/data/spells/spark_range.yaml"] == (
        "# yaml-language-server: $schema=../../../lib/schemas/power.schema.json\n"
        "title: Spark (Range)\nstats:\n  Level: 2\n  Range: \"30'\"\n"
        "description: As Spark (Touch), further away.\n"
    )


def test_apply_makes_a_block_of_a_plain_value_given_several_lines(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch),\nat range."}])
    assert d.ok, d.errors
    assert d.files["books/test-grimoire/data/spells/spark_range.yaml"].endswith("description: |-\n  As Spark (Touch),\n  at range.\n")


def test_apply_keeps_a_files_own_indentation(tmp_path):
    root = tmp_path / "index"
    shutil.copytree(FIXTURE, root)
    yaml = root / "sources/books/test-grimoire/data/classes/warlock.yaml"
    yaml.write_text(yaml.read_text().replace("\n  - level", "\n    - level").replace("\n    life", "\n      life").replace("\n    description", "\n      description"))
    d = Checker.load(root).apply("test-grimoire:life-points~2", [{"part": 1, "text": "Warlocks have\nmany more."}])
    assert d.ok, d.errors
    assert d.files["books/test-grimoire/data/classes/warlock.yaml"].endswith(
        "levels:\n    - level: 3\n      life: 40/20\n      description: |-\n        Warlocks have\n        many more.\n"
    )


def test_apply_to_a_markdown_section(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are counted,  never guessed.  \r\n"}])
    assert d.ok, d.errors
    old = (SRC / "books/test-handbook/text/wombats.md").read_text()
    assert d.files["books/test-handbook/text/wombats.md"] == old.replace("never estimated.", "never guessed.").replace("counted,", "counted, ")


def test_apply_renames_a_heading(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "heading": "Watcher’s Eye"}])
    assert d.ok, d.errors
    assert d.files["books/test-handbook/text/eyes.md"].startswith('<h2 id="assassin-s-eye">Watcher’s Eye</h2>\n\nA wombat')
    assert (d.changes[0].heading_before, d.changes[0].heading_after) == ("Assassin’s Eye", "Watcher’s Eye")


def test_apply_by_label_or_id(checker):
    ed = checker.editable_parts("test-grimoire:spark-touch")
    for key in ("Range", "range", ed.parts[0].id, "0", 0):
        d = checker.apply("test-grimoire:spark-touch", [{"part": key, "text": "Touch or Self"}])
        assert d.ok and d.changes[0].label == "Range", key


def test_draft_to_dict(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Self"}]).to_dict()
    assert d["ok"] and "+  Range: Self" in d["diff"] and "originals" not in d


def test_apply_is_quick(checker):
    t = time.perf_counter()
    checker.apply("test-handbook:mending", [{"part": 0, "text": "A wombat that has lost [life points](#life-points) sits still."}])
    assert time.perf_counter() - t < 1


# --- errors


def test_error_layout(checker):
    d = checker.apply("test-grimoire:spells", [{"part": 0, "text": "x"}])
    assert only(d.errors, "layout").message == (
        "The words of “Spells” are set into the layout of The Test Grimoire, not kept as text, so a suggestion can't change them. "
        "Report it as a problem instead, saying what should change."
    )


def test_error_unknown_part(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": "Duration", "text": "1 hour"}])
    assert only(d.errors, "unknown-part").message == (
        "“Spark (Touch)” has no part 'Duration'. Its parts that can be changed are: 0 “Range”, 1 “Description”. Name one of those, by its number or label."
    )


def test_error_duplicate_part(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Self"}, {"part": "Range", "text": "Touch or Self"}])
    assert only(d.errors, "duplicate-part").message == "“Range” is changed twice in this suggestion. Put all the new wording of “Range” in one change."


def test_error_no_change(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Touch\n"}])
    assert codes(d.errors) == ["no-change"]
    assert "the new wording is the same as the old" in d.errors[0].message
    assert codes(checker.apply("test-grimoire:spark-touch", []).errors) == ["no-change"]


def test_error_link_changed(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See [Frobnicate](#spark-range)."}])
    assert codes(d.errors) == ["link-changed"]
    assert d.errors[0].message == (
        "The link “[Frobnicate](#frobnicate)” in “Description” was changed or removed. It must stay exactly as it is: "
        "put it back as it was. To suggest a change to it, report a problem instead."
    )
    assert d.errors[0].part == 1


def test_error_link_removed(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See Frobnicate."}])
    assert codes(d.errors) == ["link-changed"]


def test_error_new_link(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As [Spark (Touch)](#spark-touch), at range."}])
    assert only(d.errors, "new-link").message == (
        "“Description” has a new link, “[Spark (Touch)](#spark-touch)”. A suggestion can change only words, bold and italics: "
        "write the words without the link, and say in your note what it should point to."
    )


def test_error_new_image(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), at range. ![a spark](spark.png)"}])
    assert only(d.errors, "new-image").message.startswith("“Description” has a new picture, “![a spark](spark.png)”.")


def test_error_new_html(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), <b>at range</b>."}])
    assert codes(d.errors) == ["new-html", "new-html"]
    assert d.errors[0].message == "“Description” has new markup, “<b>”. A suggestion can change only words, bold and italics: write the words without it."


def test_error_html_changed(checker):
    d = checker.apply("test-grimoire:accursed", [{"part": 0, "text": 'Curses the target. Nebulaïcs are immune to <glyph font="Spirit Runes">G</glyph>.'}])
    assert codes(d.errors) == []  # the tags stay; the rune inside them is a word
    d = checker.apply("test-grimoire:accursed", [{"part": 0, "text": "Curses the target. Nebulaïcs are immune to F."}])
    assert set(codes(d.errors)) == {"html-changed"}
    assert d.errors[0].message.startswith("The markup “<glyph font=\"Spirit Runes\">” in “Description” was changed or removed. It must stay exactly as it is")


def test_error_include_changed(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "text": "A wombat that watches closely sees more."}])
    assert only(d.errors, "include-changed").message.startswith(
        "The include line “<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->” in “Assassin’s Eye” was changed or removed."
    )


def test_error_new_include(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch).\n\n<!-- include: /books/test-grimoire/data/spells/frobnicate.yaml#description -->"}])
    assert only(d.errors, "new-include").message.startswith("“Description” has a new include line, “<!-- include:")
    assert "Only the rules committee can share text between books" in d.errors[0].message


def test_error_new_comment(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch). <!-- check this -->"}])
    assert only(d.errors, "new-comment").message == "“Description” has a new comment, “<!-- check this -->”. Comments aren't printed: leave it out, and put what it says in your note."


def test_error_new_code(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As `Spark (Touch)`, at range."}])
    assert only(d.errors, "new-code").message == (
        "“Description” has new code formatting, “`Spark (Touch)`”. A suggestion can change only words, bold and italics: write the words without the backticks."
    )


def test_bold_and_italics_are_allowed(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As *Spark (Touch)*, at **range**, 2 * 3 and a_b."}])
    assert d.ok, d.errors


@pytest.mark.parametrize(
    "line, shows, escaped",
    [
        ("+ 1 NAC", "a list", "\\+ 1 NAC"),
        ("- one", "a list", "\\- one"),
        ("* one", "a list", "\\* one"),
        ("1. First", "a numbered list", "1\\. First"),
        ("# Big", "a heading", "\\# Big"),
        ("> said", "a quotation", "\\> said"),
        ("| a | b |", "a table", "\\| a | b |"),
        ("```", "a block of code", "\\```"),
        ("---", "a heading or a line across the page", "\\---"),
    ],
)
def test_error_trap(checker, line, shows, escaped):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": f"As Spark (Touch), at range.\n{line}"}])
    assert only(d.errors, "trap").message == f"Line 2 of “Description” starts with “{line}”, which the books would show as {shows}. Write it as “{escaped}”."


def test_trap_escaped_is_fine(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), at range.\n\\+ 1 NAC\n#1 in its class"}])
    assert d.ok, d.errors


def test_existing_list_items_may_change(tmp_path):
    root = tmp_path / "index"
    shutil.copytree(FIXTURE, root)
    md = root / "sources/books/test-handbook/text/wombats.md"
    md.write_text(md.read_text().replace("Wombats are counted, never estimated.", "Wombats are:\n\n- counted\n- never estimated"))
    d = Checker.load(root).apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are:\n\n- counted\n- never guessed"}])
    assert d.ok, d.errors
    d = Checker.load(root).apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are:\n\n- counted\n- never guessed\n- fed"}])
    assert codes(d.errors) == ["trap"]


def test_error_schema(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": ""}])
    assert only(d.errors, "schema").message == (
        "With this change, books/test-grimoire/data/spells/spark_range.yaml no longer fits the form of a power entry: "
        "at description, '' should be non-empty. Change the new wording so that it fits (an empty part, for one, isn't allowed), or report a problem instead."
    )


def test_schema_with_a_shared_definition(checker):
    # frobnicate.yaml's id is checked through common.schema.json
    assert checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobs."}]).errors == []


def test_error_broken_ref(checker):
    d = checker.apply(
        "test-handbook:life-points",
        [{"part": 0, "heading": "Hit Points"}],
    )
    assert d.ok  # the link to it is elsewhere: a warning
    d = checker.apply("test-handbook:mending", [{"part": 0, "text": "A wombat that has lost [life points](#nowhere) sits still."}])
    assert codes(d.errors) == ["link-changed"]


def test_error_broken_ref_in_the_draft(tmp_path):
    # A section that links to its own heading, renamed in the same draft.
    root = tmp_path / "index"
    shutil.copytree(FIXTURE, root)
    md = root / "sources/books/test-handbook/text/wombats.md"
    md.write_text(md.read_text().replace("Every wombat has some life points,", "Every wombat has some [life points](#life-points),"))
    d = Checker.load(root).apply("test-handbook:life-points", [{"part": 0, "heading": "Hit Points", "text": "Every wombat has some [life points](#life-points), and loses them."}])
    assert only(d.errors, "broken-ref").message == (
        "The reference to “#life-points” in “Life Points” would lead nowhere in The Test Handbook. "
        "This suggestion renames that heading, so its link would no longer lead anywhere. Keep the heading's wording, or report a problem to have the links changed with it."
    )


def test_a_book_printing_only_the_background(tmp_path):
    # The handbook prints Accurséd's background only: the description's
    # same-book link needn't resolve there, and isn't shared with it.
    root = tmp_path / "index"
    shutil.copytree(FIXTURE, root)
    schema = root / "sources/books/lib/schemas/power.schema.json"
    schema.write_text(schema.read_text().replace('"title": {\n      "type": "string"\n    },', '"title": {\n      "type": "string"\n    },\n    "background": {\n      "type": "string"\n    },'))
    spell = root / "sources/books/test-grimoire/data/spells/accursed.yaml"
    spell.write_text(spell.read_text().replace("Curses the target.", "Curses the target, as [Frobnicate](#frobnicate).") + "background: An old curse.\n")
    sources = root / "sources.json"
    sources.write_text(sources.read_text().replace('"section": "assassin-s-eye"\n      }', '"section": "assassin-s-eye"\n      },\n      {\n        "file": "books/test-grimoire/data/spells/accursed.yaml",\n        "field": "background"\n      }'))
    c = Checker.load(root)
    assert [p.books for p in c.editable_parts("test-handbook:assassin-s-eye").parts] == [["test-handbook"], ["test-handbook"]]
    d = c.apply("test-grimoire:accursed", [{"part": 0, "text": c.editable_parts("test-grimoire:accursed").parts[0].text + " Always."}])
    assert d.ok and d.warnings == [], (d.errors, d.warnings)


def test_error_too_long(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), at range. " + "Wombat words. " * 400}])
    e = only(d.errors, "too-long")
    assert e.message.startswith("“Description” grows by 5,6")
    assert f"more than the {MAX_GROWTH:,} one suggestion may add to a part" in e.message
    assert checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark. " + "x" * (MAX_GROWTH - 20)}]).ok


def test_error_not_renameable(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "heading": "Spark"}])
    assert only(d.errors, "not-renameable").message == (
        "“Description” can't be renamed: an entry's title is part of how the books are put together. Change only its wording, or report a problem to suggest a new name."
    )


def test_error_heading_markup(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "heading": "[Wombats](#mending)"}])
    assert only(d.errors, "heading-markup").message == "The new heading of “Wombats”, “[Wombats](#mending)”, has links or markup. A heading can only be words: write it as plain words."


def test_error_heading_empty(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "heading": "  "}])
    assert only(d.errors, "heading-empty").message == "The new heading of “Wombats” is empty. Give the heading its new wording, or leave it as it is."


# --- warnings


def test_warning_glossary(checker):
    d = checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobnicates the target, whose numbat count rises by one.\nThe last line matters: it lasts an hour."}])
    assert d.ok
    assert only(d.warnings, "glossary").message == (
        "“Description” changes or removes “wombat”, which the glossary says is right as written: "
        "“Wombat: A beast that is counted, spelt so. (#1) Not \"Numbat\".” Make sure the change is meant; it will be sent with this warning."
    )


def test_warning_renamed_referenced(checker):
    d = checker.apply("test-handbook:life-points", [{"part": 0, "heading": "Hit Points"}])
    assert d.ok
    assert only(d.warnings, "renamed-referenced").message == (
        "Other text points to “Life Points”, which this suggestion renames “Hit Points”: “Mending” (The Test Handbook). "
        "Their links would stop working until the committee updates them; it will be sent with this warning."
    )
    assert d.files["books/test-handbook/text/wombats.md"].count("### Hit Points\n") == 1


def test_warning_renamed_referenced_with_an_id(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "heading": "Watcher’s Eye"}])
    assert "Their links still lead here, but may name the old heading" in only(d.warnings, "renamed-referenced").message


def test_warning_shared(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are counted, never guessed."}])
    assert only(d.warnings, "shared").message == (
        "The text of “Wombats” is printed in 2 books: The Test Grimoire and The Test Handbook. The change will appear in all of them."
    )


# --- pieces


def test_markup_and_blocks():
    assert markup("**bold** and *it* [a](#b) <i>x</i> `c`") == [("link", "[a](#b)"), ("html", "<i>"), ("html", "</i>"), ("code", "`c`")]
    assert block_kind("2) two")[2] == "2\\) two"
    assert block_kind("#hashtag") is None and block_kind("-5 life") is None


def test_parse_glossary_reads_tables_and_bullets():
    terms = parse_glossary("| Campaign Points (CP) | Points. | |\n| --- | --- |\n| Mittlenacht, ’Nacht | A place. | |\n- **wombat**: right as spelled.")
    assert [t.words for t in terms] == [["campaign points", "cp"], ["mittlenacht", "'nacht"], ["wombat"]]
    assert terms[0].line == "Campaign Points (CP): Points."
