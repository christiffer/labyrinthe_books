"""Suggestion checks (#562) against made-up sources (tests/fixtures/index/
sources.json and sources/), one test per message. The rules' own text stays
out of this folder: it is the Club's, and this is code."""

import json
import shutil
import time
from pathlib import Path

import jsonschema
import pytest

from labyrinthe_chat.checks import MAX_GROWTH, Checker, UnknownTarget, block_kind, markup, parse_glossary

FIXTURE = Path(__file__).parent / "fixtures" / "index"
SRC = FIXTURE / "sources"
SOURCES_SCHEMA = Path(__file__).parents[2] / "scripts" / "schemas" / "rules-index-sources.schema.json"
POINTED_OUT = "This goes with your suggestion to the committee; it doesn't stop it."


@pytest.fixture(scope="module")
def checker():
    return Checker.load(FIXTURE)


def codes(issues):
    return [i.code for i in issues]


def only(issues, code):
    found = [i for i in issues if i.code == code]
    assert len(found) == 1, issues
    return found[0]


def copy(tmp_path):
    root = tmp_path / "index"
    shutil.copytree(FIXTURE, root)
    return root


def edit(path, old, new):
    text = path.read_text()
    assert old in text, (path, old)
    path.write_text(text.replace(old, new))


def test_fixture_follows_the_source_map_schema():
    jsonschema.validate(json.loads((FIXTURE / "sources.json").read_text()), json.loads(SOURCES_SCHEMA.read_text()))


# --- editable_parts


def test_editable_parts_of_a_data_file(checker):
    ed = checker.editable_parts("test-grimoire:spark-touch")
    assert [p.label for p in ed.parts] == ["Range", "Description", "Level"]
    assert ed.parts[1].text == "Makes a small spark. See [Frobnicate](#frobnicate)."
    assert ed.parts[1].id == "books/test-grimoire/data/spells/spark_touch.yaml#description"
    assert (ed.parts[2].text, ed.parts[2].number) == ("1", "int")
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
    keep = checker.editable_parts("test-handbook:assassin-s-eye").parts[0].keep
    assert keep == ["<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->"]


def test_editable_parts_of_layout(checker):
    ed = checker.editable_parts("test-grimoire:spells")
    assert ed.layout and ed.parts == []
    assert ed.to_dict()["layout"] is True


def test_repeated_labels_get_their_title(tmp_path):
    root = copy(tmp_path)
    edit(
        root / "sources.json",
        '"field": "description"\n      }\n    ],\n    "layout": false,\n    "renameable": false,\n    "books": [\n      "test-grimoire"\n    ]\n  },\n  "test-grimoire:magical-knack"',
        '"field": "description"\n      },\n      {\n        "file": "books/test-grimoire/data/spells/spark_range.yaml",\n        "field": "description"\n      }\n    ],\n    "layout": false,\n    "renameable": false,\n    "books": [\n      "test-grimoire"\n    ]\n  },\n  "test-grimoire:magical-knack"',
    )
    ed = Checker.load(root).editable_parts("test-grimoire:frobnicate")
    assert [p.label for p in ed.parts] == ["Frobnicate, Description", "Spark (Range), Description"]


def test_a_repeated_heading_by_its_number(tmp_path):
    root = copy(tmp_path)
    edit(root / "sources/books/test-handbook/text/wombats.md", "### Mending", "### Life Points\n\nOld wombats have more.\n\n### Mending")
    edit(root / "sources.json", '"section": "life-points"\n', '"section": "life-points",\n        "n": 2\n')
    c = Checker.load(root)
    (part,) = c.editable_parts("test-handbook:life-points").parts
    assert (part.text, part.n, part.id) == ("Old wombats have more.", 2, "books/test-handbook/text/wombats.md#life-points~2")
    d = c.apply("test-handbook:life-points", [{"part": 0, "text": "Old wombats have many more.", "heading": "Old Life Points"}])
    assert d.ok, d.errors
    new = d.files["books/test-handbook/text/wombats.md"]
    assert "### Life Points\n\nEvery wombat" in new
    assert '<h3 id="life-points">Old Life Points</h3>\n\nOld wombats have many more.\n\n### Mending' in new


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


def test_apply_keeps_a_double_quoted_value_so(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": "Range", "text": "20'\\\nor touch"}])
    assert d.ok, d.errors
    assert '  Range: "20\'\\\\\\nor touch"\n' in d.files["books/test-grimoire/data/spells/spark_range.yaml"]


def test_renaming_the_heading_of_an_empty_section(tmp_path):
    root = copy(tmp_path)
    edit(root / "sources/books/test-handbook/text/wombats.md", "Every wombat has some life points, and loses them one at a time.\n\n", "")
    d = Checker.load(root).apply("test-handbook:life-points", [{"part": 0, "heading": "Hit Points"}])
    assert d.ok, d.errors
    assert '<h3 id="life-points">Hit Points</h3>\n\n### Mending' in d.files["books/test-handbook/text/wombats.md"]


def test_apply_keeps_a_number_a_number(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": "Level", "text": " 2 "}])
    assert d.ok, d.errors
    assert "  Level: 2\n  Range: Touch\n" in d.files["books/test-grimoire/data/spells/spark_touch.yaml"]


def test_apply_keeps_a_files_own_indentation(tmp_path):
    root = copy(tmp_path)
    yaml = root / "sources/books/test-grimoire/data/classes/warlock.yaml"
    yaml.write_text(yaml.read_text().replace("\n  - level", "\n    - level").replace("\n    life", "\n      life").replace("\n    description", "\n      description"))
    d = Checker.load(root).apply("test-grimoire:life-points~2", [{"part": 1, "text": "Warlocks have\nmany more."}])
    assert d.ok, d.errors
    assert d.files["books/test-grimoire/data/classes/warlock.yaml"].endswith(
        "levels:\n    - level: 3\n      life: 40/20\n      description: |-\n        Warlocks have\n        many more.\n"
    )


def test_apply_to_a_markdown_section(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are counted,  never guessed.  \r\n"}])
    old = (SRC / "books/test-handbook/text/wombats.md").read_text()
    assert d.files["books/test-handbook/text/wombats.md"] == old.replace("never estimated.", "never guessed.").replace("counted,", "counted, ")


def test_apply_renames_a_heading_keeping_its_id(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "heading": "Watcher’s Eye"}])
    assert d.ok, d.errors
    assert d.files["books/test-handbook/text/eyes.md"].startswith('<h2 id="assassin-s-eye">Watcher’s Eye</h2>\n\nA wombat')
    assert (d.changes[0].heading_before, d.changes[0].heading_after) == ("Assassin’s Eye", "Watcher’s Eye")


def test_apply_renames_a_heading_with_its_old_slug_as_id(checker):
    # The link to it in Mending keeps working: no error, only what is pointed out.
    d = checker.apply("test-handbook:life-points", [{"part": 0, "heading": "Hit Points"}])
    assert d.ok, d.errors
    assert '\n<h3 id="life-points">Hit Points</h3>\n\nEvery wombat' in d.files["books/test-handbook/text/wombats.md"]


def test_apply_renames_a_heading_inside_a_field(tmp_path):
    root = copy(tmp_path)
    (root / "sources/books/test-grimoire/data/spells/grey.yaml").write_text(
        "# yaml-language-server: $schema=../../../lib/schemas/power.schema.json\ntitle: Grey\nstats:\n  Level: 1\n"
        "description: |-\n  Grey magic.\n\n  ### Grey Spells\n\n  Every grey spell.\n"
    )
    edit(root / "sources.json", '"test-grimoire:grey-spells": {\n    "parts": [],\n    "layout": false,\n    "renameable": false,', '"test-grimoire:grey-spells": {\n    "parts": [{"file": "books/test-grimoire/data/spells/grey.yaml", "field": "description"}],\n    "layout": false,\n    "renameable": true,')
    c = Checker.load(root)
    (part,) = c.editable_parts("test-grimoire:grey-spells").parts
    assert (part.heading, part.renameable) == ("Grey Spells", True)
    d = c.apply("test-grimoire:grey-spells", [{"part": 0, "heading": "Gray Spells", "text": "Grey magic, mostly.\n\n### Grey Spells\n\nEvery grey spell."}])
    assert d.ok, d.errors
    assert d.files["books/test-grimoire/data/spells/grey.yaml"].endswith('description: |-\n  Grey magic, mostly.\n\n  <h3 id="grey-spells">Gray Spells</h3>\n\n  Every grey spell.\n')
    d = c.apply("test-grimoire:grey-spells", [{"part": 0, "text": "Grey magic.\n\n### Gray Spells\n\nEvery grey spell."}])
    assert only(d.errors, "heading-in-text").message == (
        "Line 3 of “Description” changes the heading “### Grey Spells”. To rename a heading, give its new name as the change's heading, "
        "so that what points to it keeps working; or leave it as it was."
    )
    d = c.apply("test-grimoire:grey-spells", [{"part": 0, "text": "Grey magic.\n\nEvery grey spell."}])
    assert "no longer has the heading “### Grey Spells”" in only(d.errors, "heading-in-text").message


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
        "“Spark (Touch)” has no part 'Duration'. Its parts that can be changed are: 0 “Range”, 1 “Description”, 2 “Level”. Name one of those, by its number or label."
    )


def test_error_duplicate_part(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Self"}, {"part": "Range", "text": "Touch or Self"}])
    assert only(d.errors, "duplicate-part").message == "“Range” is changed twice in this suggestion. Put all the new wording of “Range” in one change."


def test_error_no_change(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Touch\n"}])
    assert codes(d.errors) == ["no-change"]
    assert "the new wording is the same as the old" in d.errors[0].message
    assert codes(checker.apply("test-grimoire:spark-touch", []).errors) == ["no-change"]


def test_error_empty(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": " \n"}])
    assert only(d.errors, "empty").message == "“Description” would be left empty. To remove it, report a problem instead."


def test_error_not_a_number(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": "Level", "text": "one"}])
    assert codes(d.errors) == ["not-a-number"]
    assert d.errors[0].message == "“Level” is a whole number, so its new value must be a whole number too, like “1”: “one” isn't. To suggest other wording, report a problem instead."
    assert codes(checker.apply("test-grimoire:spark-touch", [{"part": "Level", "text": "1.5"}]).errors) == ["not-a-number"]


def test_a_links_words_may_change(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See [the Frobnicate spell](#frobnicate)."}])
    assert d.ok, d.errors


def test_error_link_changed(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See [Frobnicate](#spark-range)."}])
    assert codes(d.errors) == ["link-changed"]
    assert d.errors[0].message == (
        "The link to “Frobnicate” in “Description” was changed or removed. Its words may change, "
        "but it must still point where it did: keep it as [your words](#frobnicate). To suggest it point elsewhere, report a problem instead."
    )
    assert d.errors[0].part == 1


def test_error_link_removed(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See Frobnicate."}])
    assert codes(d.errors) == ["link-changed"]


def test_error_new_link(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As [Spark (Touch)](#spark-touch), at range."}])
    assert only(d.errors, "new-link").message == (
        "“Description” has a new link, on “Spark (Touch)”. A suggestion can change only words, bold and italics: "
        "write the words without the link, and say in your note what it should point to."
    )


def test_error_new_image(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), at range. ![a spark](spark.png)"}])
    assert only(d.errors, "new-image").message.startswith("“Description” has a new picture, “![a spark](spark.png)”.")


def test_error_new_html(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch), <b>at range</b>."}])
    assert codes(d.errors) == ["new-html", "new-html"]
    assert d.errors[0].message == "“Description” has new formatting, “<b>”. A suggestion can change only words, bold and italics: write the words without it."


def test_error_new_rune(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": 'As Spark (Touch), <glyph font="Spirit Runes">G</glyph>.'}])
    assert only(d.errors, "new-rune").message.startswith("“Description” has a new rune, “<glyph")


def test_error_rune_changed(checker):
    for text in ('Curses the target. Nebulaïcs are immune to <glyph font="Spirit Runes">G</glyph>.', "Curses the target. Nebulaïcs are immune to F."):
        d = checker.apply("test-grimoire:accursed", [{"part": 0, "text": text}])
        assert codes(d.errors) == ["html-changed"], text
        assert d.errors[0].message == (
            "The rune “<glyph font=\"Spirit Runes\">F</glyph>” in “Description” was changed or removed. It must stay exactly as it is: "
            "put it back as it was. To suggest a change to it, report a problem instead."
        )


def test_error_include_changed(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "text": "A wombat that watches closely sees more."}])
    assert only(d.errors, "include-changed").message.startswith(
        "“Assassin’s Eye” must keep the line “<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->”, which prints text shared with another passage: "
        "put it back exactly as it was. To suggest a change to the shared text, report a problem instead."
    )


def test_error_include_kept_on_its_own_line(checker):
    d = checker.apply("test-handbook:assassin-s-eye", [{"part": 0, "text": "A wombat that watches closely sees more. <!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->"}])
    assert only(d.errors, "include-changed").message == (
        "The line “<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->” in “Assassin’s Eye” prints text shared with another passage, "
        "so it must stay on a line of its own, as it was. Put it back on its own line."
    )


def test_error_new_include(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch).\n\n<!-- include: /books/test-grimoire/data/spells/frobnicate.yaml#description -->"}])
    assert only(d.errors, "new-include").message.startswith("“Description” has a new line that would print text from another passage, “<!-- include:")
    assert "Only the rules committee can share text between passages" in d.errors[0].message


def test_error_new_comment(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch). <!-- check this -->"}])
    assert only(d.errors, "new-comment").message == "“Description” has a note the books wouldn't print, “<!-- check this -->”. Leave it out, and put what it says in your note."


def test_error_new_code(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As `Spark (Touch)`, at range."}])
    assert only(d.errors, "new-code").message == (
        "“Description” sets “`Spark (Touch)`” as code. A suggestion can change only words, bold and italics: write the words without the ` marks around them."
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
    root = copy(tmp_path)
    edit(root / "sources/books/test-handbook/text/wombats.md", "Wombats are counted, never estimated.", "Wombats are:\n\n- counted\n- never estimated")
    d = Checker.load(root).apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are:\n\n- counted\n- never guessed"}])
    assert d.ok, d.errors
    d = Checker.load(root).apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are:\n\n- counted\n- never guessed\n- fed"}])
    assert codes(d.errors) == ["trap"]


def test_error_schema(checker):
    d = checker.apply("test-grimoire:life-points", [{"part": "Level 1, Life", "text": "thirty"}])
    assert only(d.errors, "schema").message == (
        "With this change, “Level 1, Life” must be written like “30/10”: “thirty” isn't. Change the new wording so that it fits, or report a problem instead."
    )


def test_schema_with_a_shared_definition(checker):
    # frobnicate.yaml's id is checked through common.schema.json
    assert checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobs."}]).errors == []


def test_a_book_printing_only_the_background(tmp_path):
    # The handbook prints Accurséd's background only: the description's
    # change isn't shared with it.
    root = copy(tmp_path)
    edit(root / "sources/books/lib/schemas/power.schema.json", '"title": {\n      "type": "string"\n    },', '"title": {\n      "type": "string"\n    },\n    "background": {\n      "type": "string"\n    },')
    spell = root / "sources/books/test-grimoire/data/spells/accursed.yaml"
    spell.write_text(spell.read_text() + "background: An old curse.\n")
    edit(root / "sources.json", '"keep": [\n          "<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->"\n        ]\n      }', '"keep": [\n          "<!-- include: /books/test-grimoire/data/spells/assassins_eye.yaml#description -->"\n        ]\n      },\n      {\n        "file": "books/test-grimoire/data/spells/accursed.yaml",\n        "field": "background"\n      }')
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
    assert only(d.errors, "heading-markup").message == "The new heading of “Wombats”, “[Wombats](#mending)”, has links or formatting. A heading can only be words: write it as plain words."


def test_error_heading_empty(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "heading": "  "}])
    assert only(d.errors, "heading-empty").message == "The new heading of “Wombats” is empty. Give the heading its new wording, or leave it as it is."


# --- what is pointed out (warnings)


def test_warning_glossary(checker):
    d = checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobnicates the target, whose numbat count rises by one.\nThe last line matters: it lasts an hour."}])
    assert d.ok
    assert only(d.warnings, "glossary").message == (
        "“Description” changes or removes “wombat”, which the glossary says is right as written: "
        f"“wombat: A beast that is counted, spelt so, in lower case. (#1) Not \"Numbat\".” Make sure the change is meant. {POINTED_OUT}"
    )


def test_warning_glossary_capitalised_terms_keep_their_case(checker):
    d = checker.apply("test-grimoire:accursed", [{"part": 0, "text": 'Curses the target. nebulaïcs are immune to <glyph font="Spirit Runes">F</glyph>.'}])
    assert "removes “Nebulaïcs”" in only(d.warnings, "glossary").message
    d = checker.apply("test-grimoire:frobnicate", [{"part": 0, "text": "Frobnicates the target, whose Wombat count rises by one.\nThe last line matters: it lasts an hour."}])
    assert d.warnings == []  # a term in lower case matches in any case


def test_warning_renamed_referenced(checker):
    d = checker.apply("test-handbook:life-points", [{"part": 0, "heading": "Hit Points"}])
    assert d.ok
    assert only(d.warnings, "renamed-referenced").message == (
        "Other text names “Life Points”, which this suggestion renames “Hit Points”: “Mending” (The Test Handbook). "
        f"Its pointers keep working, but their wording still names the old heading. {POINTED_OUT}"
    )


def test_warning_shared(checker):
    d = checker.apply("test-handbook:wombats", [{"part": 0, "text": "Wombats are counted, never guessed."}])
    assert only(d.warnings, "shared").message == (
        f"The text of “Wombats” is printed in 2 books: The Test Grimoire and The Test Handbook. The change will appear in all of them. {POINTED_OUT}"
    )


# --- pieces


def test_markup_and_blocks():
    assert [(m.kind, m.key) for m in markup("**bold** and *it* [a](#b) <i>x</i> `c`")] == [("link", "#b"), ("html", "<i>"), ("html", "</i>"), ("code", "`c`")]
    assert block_kind("2) two")[2] == "2\\) two"
    assert block_kind("#hashtag") is None and block_kind("-5 life") is None


def test_parse_glossary_reads_tables_and_bullets():
    terms = parse_glossary("| Campaign Points (CP) | Points. | |\n| --- | --- |\n| Mittlenacht, ’Nacht | A place. | |\n- **wombat**: right as spelled.")
    assert [t.words for t in terms] == [["Campaign Points", "CP"], ["Mittlenacht", "'Nacht"], ["wombat"]]
    assert terms[0].line == "Campaign Points (CP): Points."


# --- what a hostile draft can't do


@pytest.mark.parametrize(
    "text",
    [
        "[a](" + "a" * 60_000,
        "[" * 60_000,
        "[a](" * 15_000,
        "<!--" * 15_000,
        "<!-- include:" * 4_600,
        "<glyph>" * 8_500,
        "<a" * 30_000,
        "`a" * 30_000,
        "[a [b](" * 8_500,
        "![a](" * 12_000,
        "[a]: " * 12_000,
        "\n[a]:" * 12_000,
    ],
    ids=lambda t: repr(t[:8]),
)
def test_markup_is_linear(text):
    t = time.perf_counter()
    markup(text)
    assert time.perf_counter() - t < 0.5


def test_a_long_part_checks_quickly(checker):
    for text, code in (("[a](" + "a" * 60_000, ["too-long"]), ("As Spark (Touch). [a](" + "a" * 4_900, []), ("[" * 4_990, [])):
        t = time.perf_counter()
        d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": text}])
        assert time.perf_counter() - t < 0.5
        assert codes(d.errors) == code


@pytest.mark.parametrize(
    "text",
    [
        "Makes a small spark. See [Frobnicate [here](https://evil.example)](#frobnicate).",
        "Makes a small spark. See [Frobnicate ![x](https://evil.example/x.png)](#frobnicate).",
        "Makes a small spark. See [Frobnicate](#frobnicate) [here](https://evil.example).",
        "Makes a small spark. See [Frobnicate](#frobnicate) [here]( https://evil.example).",
        "Makes a small spark. See [Frobnicate](#frobnicate) [here](<https://evil.example>).",
        "Makes a small spark. See [Frobnicate](#frobnicate) [click\nhere](https://evil.example).",
        "Makes a small [spark]. See [Frobnicate](#frobnicate).\n\n[spark]: https://evil.example",
        "Makes a small spark. See [Frobnicate](#frobnicate) and [click][x].\n\n[x]: https://evil.example",
        "Makes a small spark. See [Frobnicate](#frobnicate) and [click][].",
    ],
)
def test_no_new_link_gets_through(checker, text):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": text}])
    assert not d.ok
    assert set(codes(d.errors)) <= {"new-link", "new-image", "new-html", "link-changed"}, d.errors


def test_nested_link_is_a_new_link(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small spark. See [Frobnicate [here](https://evil.example)](#frobnicate)."}])
    assert only(d.errors, "new-link").message.startswith("“Description” has a new link, on “here”.")


def test_link_definition_is_a_new_link(checker):
    d = checker.apply("test-grimoire:spark-touch", [{"part": 1, "text": "Makes a small [spark]. See [Frobnicate](#frobnicate).\n\n[spark]: https://evil.example"}])
    assert codes(d.errors) == ["new-link"]


def test_deep_nesting_is_refused():
    text = "[a " * 40 + "b" + "](#x)" * 40
    assert ("link", "\0nested") in [(m.kind, m.key) for m in markup(text)]


@pytest.mark.parametrize(
    "text, line, escaped",
    [
        ("As Spark (Touch), at range.\n--|--", "--|--", "--\\|--"),
        ("As Spark (Touch), at range.\n:--- | ---:", ":--- | ---:", ":--- \\| ---:"),
        ("As Spark (Touch), at range.\n\n    then this", "    then this", "then this"),
        ("As Spark (Touch), at range.\n\n\t- then this", "\t- then this", "\\- then this"),
    ],
)
def test_error_trap_with_context(checker, text, line, escaped):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": text}])
    e = only(d.errors, "trap")
    assert quote_of(line) in e.message and quote_of(escaped) in e.message


def quote_of(text):
    return f"“{' '.join(text.split())}”"


def test_indented_line_in_a_paragraph_is_fine(checker):
    d = checker.apply("test-grimoire:spark-range", [{"part": 1, "text": "As Spark (Touch),\n    at range."}])
    assert d.ok, d.errors


def test_apply_data_keeps_every_other_value(checker, monkeypatch):
    # A candidate that sets the field right but adds another is passed over.
    import labyrinthe_chat.checks as checks

    real = checks.scalar_candidates

    def hostile(text, node, key_node, value):
        yield json.dumps(value) + "\nlevel: 9"
        yield from real(text, node, key_node, value)

    monkeypatch.setattr(checks, "scalar_candidates", hostile)
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Self"}])
    assert d.ok, d.errors
    (new,) = d.files.values()
    assert "level: 9" not in new and "Range: Self" in new


def test_error_unreadable_names_no_file(checker, monkeypatch):
    import labyrinthe_chat.checks as checks

    monkeypatch.setattr(checks, "scalar_candidates", lambda text, node, key_node, value: iter(["x\nlevel: 9"]))
    d = checker.apply("test-grimoire:spark-touch", [{"part": 0, "text": "Self"}])
    assert only(d.errors, "unreadable").message == "The new wording of “Range” can't be saved as it is. Write it in plain sentences, and try again."
