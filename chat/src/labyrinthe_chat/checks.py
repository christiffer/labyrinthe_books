"""Suggestions: a draft's checks before it can be sent (#562).

Pure: no network, no database. Both the contributor's MCP tools and the
suggest page use it (docs/architecture/suggestion_checks.md). It reads the
edition's source map (`sources.json`) and sources (`sources/`), which ship in
the rules index folder (scripts/source_map.py, #559):

- `Checker.editable_parts(ref)`: a target's parts (a data file's prose or
  value, a Markdown file's section), labelled, with their current wording.
- `Checker.apply(ref, changes)`: the changes applied to the sources, as the
  new files and each part's before and after, with the checks' errors (the
  draft can't be sent) and warnings: what the checks point out, which goes
  with the suggestion without stopping it (product before_sending 5).

A change to a data file replaces only that value's bytes in the file, in the
value's own style (a `|-` block stays a block, a number stays a number), so
the rest of the file is untouched for Take-up. A renamed heading keeps its old
slug as its id, so what points to it keeps working. Every message is plain
English, says where, and says how to fix it.
"""

from __future__ import annotations

import copy
import difflib
import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

import jsonschema
import referencing
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

# A part may grow by at most this many characters.
MAX_GROWTH = 5_000


def too_long(before: str, after: str) -> bool:
    """Whether a part's new wording grows by more than a suggestion may add:
    refused on its length alone, before anything reads the text."""
    return len(after) - len(before) > MAX_GROWTH


# --- Markdown, as scripts/source_map.py reads it ---------------------------

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")
HTML_HEADING = re.compile(r'^<h([1-6])(?: id="([^"]+)")?>(.*?)</h\1>\s*$')
TAG = re.compile(r"<[^>]+>")


def slug(title: str) -> str:
    """As books/lib/refs.typ makes one: lower case, each run of characters
    other than letters and digits a hyphen."""
    return re.sub(r"[\W_]+", "-", title.lower()).strip("-")


@dataclass
class Section:
    key: str | None  # the heading's id or slug; None for the text before the first heading
    heading: str | None  # the heading's text
    heading_line: int | None  # its line, in text.split("\n")
    start: int  # the body's first line
    end: int  # the line after the body


def sections(text: str) -> list[Section]:
    """A Markdown file's sections, each from its heading to the next heading
    (at any level), as scripts/source_map.py splits them."""
    lines = text.split("\n")
    out = [Section(None, None, None, 0, len(lines))]
    fence = False
    for i, line in enumerate(lines):
        if line.startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else HEADING.match(line)
        h = None if fence or m else HTML_HEADING.match(line)
        if m or h:
            out[-1].end = i
            title = m.group(2) if m else h.group(3)
            key = (h.group(2) if h else None) or slug(TAG.sub("", title))
            out.append(Section(key, title, i, i + 1, len(lines)))
    return out


def core(lines: list[str], start: int, end: int) -> tuple[int, int]:
    """The body's lines without the blank lines around them."""
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return start, end


# --- Inline markup: what may change and what must stay -----------------------

# Contributor text may be long (a part's text may be 60,000 characters), and
# the regexes run while the server holds the GIL: every one here is linear.
# Unbounded runs are possessive, and what is closed by a fixed string (a
# comment, a rune) is found with str.find rather than a lazy `.*?`.
INCLUDE_BODY = re.compile(r"\s*(?:include|power):")
RUNE_OPEN = re.compile(r"<glyph\b[^<>]*+>")
# A link or picture: [words](address "title"), [words][label] or [words][].
# Its words may hold one level of brackets ([a [b] c](…)); a link nested in
# them is found by markup() on a further pass.
LINK = re.compile(
    r"(!?)\[((?:[^\[\]\\]|\\.|\[(?:[^\[\]\\]|\\.)*+\])*+)\]"
    r"(?:\([ \t]*+\n?[ \t]*+(<[^<>\n]*+>|[^()\s]*+(?:\([^()\s]*+\)[^()\s]*+)*+)"
    r"(?:\s++(?:\"[^\"]*+\"|'[^']*+'|\([^()]*+\)))?\s*+\)"
    r"|\[((?:[^\[\]\\]|\\.)*+)\])",
    re.S,
)
# A link reference definition, "[label]: address", which makes [label] a link.
DEFINITION = re.compile(r"^ {0,3}\[((?:[^\[\]\\\n]|\\.)++)\]:[ \t]*+\n?[ \t]*+(\S*)", re.M)
HTML = re.compile(r"</?[A-Za-z][^<>]*+>")
CODE = re.compile(r"(`+)[^`].*?\1", re.S)
# Nesting deeper than this is never in the sources: it is refused as a new link.
MAX_NESTING = 16


@dataclass(frozen=True)
class Mark:
    kind: str  # include, comment, rune, image, link, html, code
    key: str  # what must stay: a link's address, else the mark as written
    shown: str  # as written
    words: str = field(default="", compare=False)  # a link's or picture's words


def delimited(text: str, opening: re.Pattern | str, closing: str):
    """The spans from each opening to the first closing after it, in linear
    time: (start, end) pairs."""
    pos = 0
    while True:
        if isinstance(opening, str):
            start = text.find(opening, pos)
            body = start + len(opening)
        else:
            m = opening.search(text, pos)
            start, body = (m.start(), m.end()) if m else (-1, -1)
        if start < 0:
            return
        end = text.find(closing, body)
        if end < 0:
            return
        pos = end + len(closing)
        yield start, pos


def cut(text: str, spans: list[tuple[int, int]]) -> str:
    """The text with each span replaced by a space."""
    out, pos = [], 0
    for a, b in spans:
        out += [text[pos:a], " "]
        pos = b
    return "".join(out) + text[pos:]


def markup(text: str) -> list[Mark]:
    """The markup in a text beyond words, bold and italics. A link's own
    words are words: only its address is markup (product
    what_can_be_changed 5). A link inside another link's words counts as a
    link of its own, and so does a link reference definition."""
    out = []
    spans = list(delimited(text, "<!--", "-->"))
    for a, b in spans:
        kind = "include" if INCLUDE_BODY.match(text, a + 4) else "comment"
        out.append(Mark(kind, text[a:b], text[a:b]))
    text = cut(text, spans)
    spans = list(delimited(text, RUNE_OPEN, "</glyph>"))
    out += [Mark("rune", text[a:b], text[a:b]) for a, b in spans]
    text = cut(text, spans)
    for m in DEFINITION.finditer(text):
        out.append(Mark("link", f"[{m.group(1).casefold()}]: {m.group(2)}", m.group(0).strip(), m.group(1)))
    text = DEFINITION.sub(" ", text)

    def link(m: re.Match) -> str:
        if m.group(1):
            out.append(Mark("image", m.group(0), m.group(0), m.group(2)))
        elif m.group(3) is not None:
            out.append(Mark("link", m.group(3).strip("<>"), m.group(0), m.group(2)))
        else:  # a reference: [words][label], or [words][] for the words as label
            label = m.group(4) or m.group(2)
            out.append(Mark("link", f"[{' '.join(label.split()).casefold()}]", m.group(0), m.group(2)))
        return f" {m.group(2)} "  # its words, searched again for links nested in them

    for _ in range(MAX_NESTING):
        text, n = LINK.subn(link, text)
        if not n:
            break
    else:
        if LINK.search(text):
            out.append(Mark("link", "\0nested", text[:60], "links nested in links"))
    out += [Mark("html", m.group(0), m.group(0)) for m in HTML.finditer(text)]
    text = HTML.sub(" ", text)
    out += [Mark("code", m.group(0), m.group(0)) for m in CODE.finditer(text)]
    return out


# Lines Markdown would make a block of their own, with how to escape each.
BLOCKS = [
    ("heading", re.compile(r"^( {0,3})(#{1,6})(?=[ \t]|$)"), "a heading"),
    ("list", re.compile(r"^( {0,3})([-+*])(?=[ \t]|$)"), "a list"),
    ("list", re.compile(r"^( {0,3})(\d{1,9}[.)])(?=[ \t]|$)"), "a numbered list"),
    ("quote", re.compile(r"^( {0,3})(>)"), "a quotation"),
    ("table", re.compile(r"^( {0,3})(\|)"), "a table"),
    # A table's delimiter row without a leading pipe ("a | b" above "--|--"):
    # the first pipe is escaped.
    ("table", re.compile(r"^( {0,3}:?-++:?[ \t]*+)(\|)(?=[ \t]*+:?-++:?[ \t]*+(?:\|[ \t]*+:?-++:?[ \t]*+)*+\|?[ \t]*+$)"), "a table"),
    ("code", re.compile(r"^( {0,3})(```|~~~)"), "a block of code"),
    ("rule", re.compile(r"^( {0,3})(=+|-+|\*+|_+)[ \t]*$"), "a heading or a line across the page"),
]
INDENTED = re.compile(r"^(?: {4}|[ ]{0,3}\t)[ \t]*+\S")


def block_kind(line: str) -> tuple[str, str, str] | None:
    """(kind, what the books would show, the line escaped) for a line that
    starts a block, else None."""
    for kind, pattern, shows in BLOCKS:
        m = pattern.match(line)
        if m:
            indent, marker = m.group(1), m.group(2)
            if marker[-1] in ".)":
                escaped = f"{marker[:-1]}\\{marker[-1]}"
            else:
                escaped = "\\" + marker
            return kind, shows, indent + escaped + line[m.end(2) :]
    return None


def line_kind(lines: list[str], j: int) -> tuple[str, str, str | None] | None:
    """block_kind of a line among its lines, with what needs the line
    before it: a line indented by four spaces or a tab after a blank line
    (or first) is a block of code. An HTML heading is ("heading", …, None)."""
    line = lines[j]
    if INDENTED.match(line) and (j == 0 or not lines[j - 1].strip()):
        bare = line.lstrip(" \t")
        k = block_kind(bare)
        return "code", "a block of code", k[2] if k else bare
    k = block_kind(line)
    if k is None and HTML_HEADING.match(line):
        return "heading", "a heading", None
    return k


# --- The glossary -----------------------------------------------------------


@dataclass
class Term:
    words: list[str]
    line: str  # its glossary entry, as quoted in a warning


def parse_glossary(text: str) -> list[Term]:
    """GLOSSARY.md's terms and names: the first cell of each table row
    ("Duff, Natal"; "Campaign Points (CP)"), or a bullet's bold term."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        cells = None
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not cells[0] or set(cells[0]) <= set("-: ") or cells[0] in ("Term", "Name"):
                continue
        else:
            m = re.match(r"^[-*] \*\*(.+?)\*\*:?\s*(.*)$", line)
            if m:
                cells = [m.group(1), m.group(2)]
        if not cells:
            continue
        words = []
        for w in cells[0].split(","):
            w = w.strip().strip("\"“”")
            m = re.match(r"^(.*?)\s*\((.+)\)$", w)
            words += [m.group(1), m.group(2)] if m else [w]
        quote = f"{cells[0]}: {cells[1]}" if len(cells) > 1 and cells[1] else cells[0]
        if len(cells) > 2 and cells[2]:
            quote += f" Not {cells[2]}."
        out.append(Term([fold_quotes(w) for w in words if w], quote))
    return out


def fold_quotes(text: str) -> str:
    return text.replace("’", "'").replace("‘", "'")


def term_count(word: str, text: str) -> int:
    """How often a glossary term is in a text, a plural included. A term
    with a capital ("Held", "IM") is matched as written; one in lower case
    in any case."""
    text = fold_quotes(text)
    flags = 0 if word != word.lower() else re.IGNORECASE
    return len(re.findall(rf"(?<!\w){re.escape(word)}(?:s|es|'s)?(?!\w)", text, flags))


# --- Data files: fields by path ---------------------------------------------


def resolve(node: Any, path: str) -> tuple[list[Any], Any] | None:
    """A field's path ("levels[2].description", "stats.Available To") as
    keys and indices, and its value, in data loaded from YAML. A key may
    contain dots: the longest key that fits is taken."""
    keys: list[Any] = []
    rest = path
    while rest:
        if rest.startswith("["):
            m = re.match(r"^\[(\d+)\]", rest)
            if not m or not isinstance(node, list) or int(m.group(1)) >= len(node):
                return None
            keys.append(int(m.group(1)))
            node = node[int(m.group(1))]
            rest = rest[m.end() :]
        else:
            rest = rest.removeprefix(".")
            if not isinstance(node, dict):
                return None
            fits = [k for k in node if isinstance(k, str) and (rest == k or rest.startswith((k + ".", k + "[")))]
            if not fits:
                return None
            k = max(fits, key=len)
            keys.append(k)
            node = node[k]
            rest = rest[len(k) :]
    return keys, node


def node_at(root: Any, keys: list[Any]) -> tuple[Any, Any]:
    """The YAML node of a field (from ruamel's composer), and the node that
    names it: its key, or None for a list's item."""
    node, key_node = root, None
    for k in keys:
        if isinstance(k, int):
            node, key_node = node.value[k], None
        else:
            key_node, node = next((kn, vn) for kn, vn in node.value if kn.value == k)
    return node, key_node


def humanise(key: str) -> str:
    return (key[:1].upper() + key[1:]).replace("_", " ")


def item_name(item: Any) -> str | None:
    """What names an item of a list: its title, level, class or label."""
    if not isinstance(item, dict):
        return None
    for k, fmt in (("title", "{}"), ("level", "Level {}"), ("class", "{}"), ("label", "{}"), ("tier", "Tier {}"), ("stage", "Stage {}"), ("rank", "Rank {}")):
        if isinstance(item.get(k), (str, int)) and str(item[k]).strip():
            return fmt.format(item[k])
    return None


def field_label(data: Any, keys: list[Any]) -> str:
    """A field's label as a contributor would name it: "Description",
    "Range", "Level 3", "Level 3, Life", "Row 2, Cost"."""
    pieces: list[str] = []
    node, table, state, key = data, None, None, None
    for k in keys:
        if isinstance(k, int):
            item = node[k]
            if state == "rows":
                pieces.append(f"Row {k + 1}")
                state = "cells"
                node = item
                continue
            if state == "cells":  # a cell, named by its column
                cols = table.get("columns") if isinstance(table, dict) else None
                named = isinstance(cols, list) and k < len(cols) and isinstance(cols[k], str) and cols[k].strip()
                pieces.append(cols[k] if named else f"column {k + 1}")
            elif state == "columns":
                pieces.append(f"Column {k + 1} heading")
            elif isinstance(item, dict):
                if pieces and key is not None and pieces[-1] == humanise(str(key)):
                    pieces.pop()  # "Level 3", not "Levels, Level 3"
                pieces.append(item_name(item) or f"{humanise(str(key or 'item'))} {k + 1}")
            else:
                pieces.append(f"line {k + 1}")
            state = None
        else:
            if state == "stats":
                pieces.append(k)
                state = None
            elif k in ("rows", "columns"):
                table, state = node, k
            elif k == "stats":
                state = "stats"
            elif k == "description" and pieces:
                state = None  # "Level 3", not "Level 3, Description"
            elif pieces and pieces[-1].startswith(humanise(k) + " ") and item_name(node) == pieces[-1]:
                state = None  # "Tier Basic", not "Tier Basic, Tier"
            else:
                pieces.append(humanise(k))
                state = None
            key = k
        node = node[k]
    return ", ".join(pieces) or "Text"


# --- Results ---------------------------------------------------------------


@dataclass
class Part:
    index: int
    id: str  # "<file>#<field>", or "<file>#<section>" ("<file>#" for the text before the first heading; "~n" for a repeated heading)
    label: str
    file: str
    field: str | None
    section: str | None
    text: str  # the current wording, as Markdown (a number as written)
    heading: str | None  # the heading it may rename: its section's, or one inside its field
    renameable: bool  # its heading may be renamed
    n: int = 1  # which of the file's sections with this key
    number: str | None = None  # "int" or "float" for a value that is a number
    keep: list[str] = field(default_factory=list)  # include and power lines that must stay
    books: list[str] = field(default_factory=list)  # the books that print it


@dataclass
class Editable:
    ref: str
    title: str
    book: str
    layout: bool  # set into a chapter's layout: it can only be reported
    renameable: bool
    books: list[str]  # every book that prints one of its parts
    parts: list[Part]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Issue:
    level: Literal["error", "warning"]  # an error stops the suggestion; a warning is pointed out, and goes with it
    code: str
    message: str
    part: int | None = None  # the part's index, when it is about one


@dataclass
class PartChange:
    part: int
    label: str
    file: str
    before: str
    after: str
    heading_before: str | None = None
    heading_after: str | None = None


@dataclass
class Draft:
    ref: str
    changes: list[PartChange]
    files: dict[str, str]  # the changed files' new contents, by path
    originals: dict[str, str]
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """Whether it can be sent."""
        return not self.errors

    def diff(self) -> str:
        """A unified diff of the changed files, as Take-up applies them."""
        out = []
        for path, new in self.files.items():
            out += difflib.unified_diff(
                self.originals[path].splitlines(keepends=True), new.splitlines(keepends=True), f"a/{path}", f"b/{path}"
            )
        return "".join(out)

    def to_dict(self) -> dict:
        d = asdict(self)
        d.pop("originals")
        d["ok"] = self.ok
        d["diff"] = self.diff()
        return d


class UnknownTarget(LookupError):
    def __init__(self, ref: str):
        super().__init__(f"There is no entry “{ref}” in this edition. Look it up with search, and use the ref it gives.")
        self.ref = ref


class SourceError(Exception):
    """A change the sources can't take (it would make the file unreadable)."""


# --- The checker -------------------------------------------------------------

POINTED_OUT = "This goes with your suggestion to the committee; it doesn't stop it."
INT = re.compile(r"^[-+]?\d+$")
FLOAT = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)$")


def normalise_text(text: str) -> str:
    """A contributor's text as it is kept: Unix line ends, no spaces at the
    ends of lines, no blank lines around it."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip("\n")


def quote(text: str, limit: int = 60) -> str:
    text = " ".join(text.split())
    return f"“{text if len(text) <= limit else text[: limit - 1] + '…'}”"


def find_section(text: str, key: str | None, n: int = 1) -> Section | None:
    """The nth section of a Markdown text with this key."""
    hits = [s for s in sections(text) if s.key == key]
    return hits[n - 1] if len(hits) >= n else None


def renamed_heading(line: str, new: str, key: str) -> str:
    """A heading line with new words, keeping its target: an ATX heading
    becomes an HTML one with its old slug as its id (CLAUDE.md, "A shared
    title"), so that pointers to it keep working."""
    h = HTML_HEADING.match(line)
    if h:
        level, hid = h.group(1), h.group(2) or key
        return f'<h{level} id="{hid}">{new}</h{level}>'
    m = HEADING.match(line)
    return f'<h{len(m.group(1))} id="{key}">{new}</h{len(m.group(1))}>'


def part_key(p: dict | Part) -> tuple:
    get = p.get if isinstance(p, dict) else lambda k, d=None: getattr(p, k, d)
    if get("field") is not None:
        return (get("file"), get("field"))
    return (get("file"), get("section"), get("n") or 1)


class Checker:
    """The edition's sources and source map, from the rules index folder."""

    def __init__(self, index_dir: Path):
        self.dir = Path(index_dir)
        self.root = self.dir / "sources"
        self.map: dict[str, dict] = json.loads((self.dir / "sources.json").read_text(encoding="utf-8"))
        self.titles: dict[str, str] = {}
        self.entry_book: dict[str, str] = {}
        self.also_in: dict[str, list[str]] = {}
        self.aliases: dict[str, list[str]] = {}
        with open(self.dir / "entries.jsonl", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    self.titles[e["ref"]] = e["title"]
                    self.entry_book[e["ref"]] = e["book"]
                    # Each other book's {book, ref, pdf_page} (#555), or a
                    # plain book id in older indexes.
                    self.also_in[e["ref"]] = [a["book"] if isinstance(a, dict) else a for a in e.get("also_in", [])]
                    self.aliases[e["ref"]] = e.get("aliases", [])
        self.refs_in: dict[str, list[str]] = json.loads((self.dir / "refs_in.json").read_text(encoding="utf-8"))
        self.book_titles = {b["book"]: b["title"] for b in json.loads((self.dir / "books.json").read_text(encoding="utf-8"))}
        glossary = self.root / "GLOSSARY.md"
        if not glossary.exists():
            glossary = self.dir / "glossary.md"
        self.glossary = parse_glossary(glossary.read_text(encoding="utf-8")) if glossary.exists() else []
        # The targets of each part, and the books that print it: those
        # targets' books and the books that print the same entries (also_in).
        # Per part, not per file: another book may print only a file's
        # background (CLAUDE.md, Shared content).
        self.part_refs: dict[tuple, list[str]] = defaultdict(list)
        self.part_books: dict[tuple, set[str]] = defaultdict(set)
        for ref, rec in self.map.items():
            for p in rec["parts"]:
                self.part_refs[part_key(p)].append(ref)
                self.part_books[part_key(p)].update([self.entry_book.get(ref, ref.split(":")[0]), *self.also_in.get(ref, [])])
        self._validators: dict[Path, Any] = {}
        self._registry: referencing.Registry | None = None

    @classmethod
    def load(cls, index_dir: Path) -> "Checker":
        return cls(index_dir)

    # -- reading

    def read(self, path: str) -> str:
        p = (self.root / path).resolve()
        if not p.is_relative_to(self.root.resolve()):
            raise SourceError(f"{path} is outside the sources")
        return p.read_text(encoding="utf-8")

    def book_title(self, book: str) -> str:
        return self.book_titles.get(book, book)

    def entry_name(self, ref: str) -> str:
        book = self.entry_book.get(ref, ref.split(":")[0])
        return f"“{self.titles.get(ref, ref)}” ({self.book_title(book)})"

    def slugs(self, ref: str) -> set[str]:
        """The slugs a target's heading may have: its own and its aliases'."""
        return {r.split(":", 1)[1].split("~")[0] for r in [ref, *self.aliases.get(ref, [])]}

    def printed_by(self, part: Part) -> set[str]:
        """The books that print a part."""
        return self.part_books.get(part_key(part), set())

    def editable_parts(self, ref: str) -> Editable:
        rec = self.map.get(ref)
        if rec is None:
            raise UnknownTarget(ref)
        slugs = self.slugs(ref)
        parts = []
        data_cache: dict[str, Any] = {}
        context: dict[int, str] = {}  # what tells repeated labels apart
        for i, p in enumerate(rec["parts"]):
            text = self.read(p["file"])
            stem = humanise(Path(p["file"]).stem.replace("_", " "))
            keep = list(p.get("keep", []))
            if "field" in p:
                if p["file"] not in data_cache:
                    data_cache[p["file"]] = YAML(typ="safe", pure=True).load(text)
                data = data_cache[p["file"]]
                found = resolve(data, p["field"])
                if found is None or isinstance(found[1], bool) or not isinstance(found[1], (str, int, float)):
                    raise SourceError(f"{p['file']} has no field {p['field']} with words or a value")
                keys, value = found
                number = None if isinstance(value, str) else type(value).__name__
                value_text = value.strip("\n") if isinstance(value, str) else str(value)
                # A heading of this target's inside the field (a data file's prose).
                heading = None
                if isinstance(value, str) and rec["renameable"]:
                    sec = next((s for s in sections(value) if s.key in slugs), None)
                    heading = sec.heading if sec else None
                part = Part(i, f"{p['file']}#{p['field']}", field_label(data, keys), p["file"], p["field"], None, value_text, heading, heading is not None, number=number, keep=keep)
                # The nearest title around the field: its table's, its entry's or its file's.
                titled = [x for x in [data, *walk(data, keys)] if isinstance(x, dict) and isinstance(x.get("title"), str)]
                context[i] = titled[-1]["title"] if titled else stem
            else:
                n = p.get("n", 1)
                sec = find_section(text, p["section"], n)
                if sec is None:
                    raise SourceError(f"{p['file']} has no section {p['section']}")
                lines = text.split("\n")
                a, b = core(lines, sec.start, sec.end)
                label = TAG.sub("", sec.heading) if sec.heading else self.titles.get(ref, "Text")
                renameable = rec["renameable"] and sec.heading is not None and sec.key in slugs
                section_id = f"{p['section'] or ''}" + (f"~{n}" if n > 1 else "")
                part = Part(i, f"{p['file']}#{section_id}", label, p["file"], None, p["section"], "\n".join(lines[a:b]), sec.heading, renameable, n=n, keep=keep)
                context[i] = stem
            parts.append(part)
        # A label repeated (cost tables, a heading in several files): put the
        # table's or file's title in front, and number what is left.
        for _ in range(2):
            seen = Counter(part.label for part in parts)
            for part in parts:
                if seen[part.label] > 1 and not part.label.startswith(context[part.index] + ", "):
                    part.label = f"{context[part.index]}, {part.label}"
        seen, nth = Counter(part.label for part in parts), Counter()
        for part in parts:
            part.books = sorted(self.printed_by(part))
            if seen[part.label] > 1:
                nth[part.label] += 1
                part.label = f"{part.label} ({nth[part.label]})"
        return Editable(ref, self.titles.get(ref, ref), self.entry_book.get(ref, ref.split(":")[0]), rec["layout"], rec["renameable"], rec["books"], parts)

    # -- applying

    def apply(self, ref: str, changes: list[dict]) -> Draft:
        """Apply changes ([{part, text?, heading?}], part being an index, id or
        label from editable_parts) and check the result."""
        ed = self.editable_parts(ref)
        name = f"“{ed.title}”"
        draft = Draft(ref, [], {}, {})
        err = lambda code, msg, part=None: draft.errors.append(Issue("error", code, msg, part))
        warn = lambda code, msg, part=None: draft.warnings.append(Issue("warning", code, msg, part))

        if ed.layout:
            err("layout", f"The words of {name} are set into the layout of {self.book_title(ed.book)}, not kept as text, so a suggestion can't change them. Report it as a problem instead, saying what should change.")
            return draft
        if not changes:
            err("no-change", f"This suggestion doesn't change anything in {name}. Give the new wording of at least one part.")
            return draft

        wanted: dict[int, PartChange] = {}
        for c in changes:
            part = self.find_part(ed, c.get("part"))
            if part is None:
                labels = ", ".join(f"{p.index} “{p.label}”" for p in ed.parts) or "none"
                err("unknown-part", f"{name} has no part {c.get('part')!r}. Its parts that can be changed are: {labels}. Name one of those, by its number or label.")
                continue
            if part.index in wanted:
                err("duplicate-part", f"“{part.label}” is changed twice in this suggestion. Put all the new wording of “{part.label}” in one change.", part.index)
                continue
            after = normalise_text(str(c["text"])) if c.get("text") is not None else part.text
            if part.number:
                after = after.strip()
            heading_after = None
            if c.get("heading") is not None:
                heading_after = " ".join(str(c["heading"]).split())
                if not part.renameable:
                    what = "an entry's title" if part.heading is None else "this heading"
                    err("not-renameable", f"“{part.label}” can't be renamed: {what} is part of how the books are put together. Change only its wording, or report a problem to suggest a new name.", part.index)
                    continue
                if heading_after == part.heading:
                    heading_after = None
            if after == part.text and heading_after is None:
                continue
            wanted[part.index] = PartChange(part.index, part.label, part.file, part.text, after, part.heading if heading_after is not None else None, heading_after)
        draft.changes = [wanted[i] for i in sorted(wanted)]
        if not draft.changes and not draft.errors:
            err("no-change", f"This suggestion doesn't change anything in {name}: the new wording is the same as the old. Give the new wording of at least one part.")
        if not draft.changes:
            return draft

        parts = {p.index: p for p in ed.parts}
        for ch in draft.changes:
            p = parts[ch.part]
            if p.number:
                self.check_number(p, ch, err)
            else:
                self.check_text(p, ch, err)
            if ch.heading_after and p.field is not None and not draft.errors:
                # A heading inside a field: renamed in the field's own text.
                lines = ch.after.split("\n")
                sec = next(s for s in sections(ch.after) if s.key in self.slugs(ref))
                lines[sec.heading_line] = renamed_heading(lines[sec.heading_line], ch.heading_after, sec.key)
                ch.after = "\n".join(lines)
        if any(i.code == "too-long" for i in draft.errors):
            # Refused on its length alone: the rest would read the whole text.
            return draft

        # The new files (but not with a number that isn't one).
        not_numbers = {i.part for i in draft.errors if i.code == "not-a-number"}
        by_file: dict[str, list[PartChange]] = defaultdict(list)
        for ch in draft.changes:
            if ch.part not in not_numbers:
                by_file[ch.file].append(ch)
        for path, chs in by_file.items():
            original = self.read(path)
            draft.originals[path] = original
            try:
                if path.endswith(".md"):
                    new = self.apply_markdown(original, [(parts[c.part], c) for c in chs])
                else:
                    new = self.apply_data(original, [(parts[c.part], c) for c in chs])
            except SourceError as e:
                err("unreadable", str(e))
                continue
            draft.files[path] = new
            if path.endswith(".yaml"):
                self.check_schema(path, original, new, [parts[c.part] for c in chs], err)

        self.warn_glossary(draft, warn)
        self.warn_renamed(ed, draft, parts, warn)
        self.warn_shared(draft, parts, warn)
        return draft

    @staticmethod
    def find_part(ed: Editable, key: Any) -> Part | None:
        if isinstance(key, bool):
            return None
        if isinstance(key, int) or (isinstance(key, str) and key.isdigit()):
            i = int(key)
            return ed.parts[i] if 0 <= i < len(ed.parts) else None
        for p in ed.parts:
            if key in (p.id, p.label):
                return p
        if isinstance(key, str):  # a label, case aside
            hits = [p for p in ed.parts if p.label.casefold() == key.casefold()]
            return hits[0] if len(hits) == 1 else None
        return None

    # -- the checks on a part

    def check_number(self, part: Part, ch: PartChange, err) -> None:
        pattern, kind = (INT, "a whole number") if part.number == "int" else (FLOAT, "a number")
        if not pattern.match(ch.after):
            err("not-a-number", f"“{part.label}” is {kind}, so its new value must be {kind} too, like “{part.text}”: {quote(ch.after)} isn't. To suggest other wording, report a problem instead.", part.index)

    def link_name(self, part: Part, key: str, words: str) -> str:
        """What a link is called in a message: its target's title, else its words."""
        if key.startswith("#"):
            ref = key[1:] if ":" in key else f"{part.file.split('/')[1]}:{key[1:]}"
            if ref in self.titles:
                return self.titles[ref]
        return " ".join(words.split()) or key

    def check_text(self, part: Part, ch: PartChange, err) -> None:
        where = f"“{part.label}”"
        if not ch.after and ch.before:
            err("empty", f"{where} would be left empty. To remove it, report a problem instead.", part.index)
        growth = len(ch.after) - len(ch.before)
        if too_long(ch.before, ch.after):
            # Before anything else reads the text: it may be long.
            err("too-long", f"{where} grows by {growth:,} characters, more than the {MAX_GROWTH:,} one suggestion may add to a part. Split it into smaller suggestions, or report a problem to propose a longer rewrite.", part.index)
            return
        before, after = markup(ch.before), markup(ch.after)
        old = Counter((m.kind, m.key) for m in before)
        new = Counter((m.kind, m.key) for m in after)
        shown = {(m.kind, m.key): m for m in after + before}
        removed, added = old - new, new - old
        for (kind, key), n in removed.items():
            mark = shown[(kind, key)]
            what = quote(mark.shown, 200)
            if kind == "link":
                msg = f"The link to “{self.link_name(part, key, mark.words)}” in {where} was changed or removed. Its words may change, but it must still point where it did: keep it as [your words]({key}). To suggest it point elsewhere, report a problem instead."
            elif kind == "include":
                msg = f"{where} must keep the line {what}, which prints text shared with another passage: put it back exactly as it was. To suggest a change to the shared text, report a problem instead."
            else:
                noun = {"image": "picture", "rune": "rune", "comment": "note that isn't printed", "code": "text set as code", "html": "formatting"}[kind]
                msg = f"The {noun} {what} in {where} was changed or removed. It must stay exactly as it is: put it back as it was. To suggest a change to it, report a problem instead."
            code = {"include": "include-changed", "link": "link-changed", "image": "link-changed"}.get(kind, "html-changed")
            err(code, msg, part.index)
        changed = Counter(k for (k, _), n in removed.items() for _ in range(n))
        only = "A suggestion can change only words, bold and italics"
        for (kind, key), n in added.items():
            if changed[kind] >= n:
                changed[kind] -= n  # the other side of a changed one, reported above
                continue
            changed[kind] = 0
            mark = shown[(kind, key)]
            text = quote(mark.shown)
            words = quote(mark.words) if mark.words.strip() else text
            msg = {
                "link": f"{where} has a new link, on {words}. {only}: write the words without the link, and say in your note what it should point to.",
                "image": f"{where} has a new picture, {text}. {only}: leave the picture out, and describe it in your note.",
                "include": f"{where} has a new line that would print text from another passage, {text}. Only the rules committee can share text between passages: leave the line out, and say in your note what should be shared.",
                "comment": f"{where} has a note the books wouldn't print, {text}. Leave it out, and put what it says in your note.",
                "rune": f"{where} has a new rune, {text}. {only}: describe the rune in your note instead.",
                "html": f"{where} has new formatting, {text}. {only}: write the words without it.",
                "code": f"{where} sets {text} as code. {only}: write the words without the ` marks around them.",
            }[kind]
            err("new-" + kind, msg, part.index)

        # Lines another file is printed in stay lines of their own.
        new_lines = [line.strip() for line in ch.after.split("\n")]
        for line in part.keep:
            if line in ch.after and new_lines.count(line) < ch.before.split("\n").count(line):
                err("include-changed", f"The line {quote(line, 200)} in {where} prints text shared with another passage, so it must stay on a line of its own, as it was. Put it back on its own line.", part.index)

        # A line that starts a block (a list item, a heading…) where the old
        # text had none: a list item already there may be reworded, but a
        # heading inside the text is renamed as a heading, not as text.
        old_lines, new_lines = ch.before.split("\n"), ch.after.split("\n")
        ops = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes()
        for op, i1, i2, j1, j2 in ops:
            if op == "equal":
                continue
            for j in range(j1, j2):
                k = line_kind(new_lines, j)
                i = i1 + j - j1
                was = line_kind(old_lines, i) if op == "replace" and i < i2 else None
                if k and was and k[0] == was[0] == "heading":
                    err("heading-in-text", f"Line {j + 1} of {where} changes the heading {quote(old_lines[i], 60)}. To rename a heading, give its new name as the change's heading, so that what points to it keeps working; or leave it as it was.", part.index)
                elif k and (was is None or was[0] != k[0]):
                    line = new_lines[j]
                    if k[2] is None:
                        continue  # new HTML: reported above
                    err("trap", f"Line {j + 1} of {where} starts with {quote(line, 40)}, which the books would show as {k[1]}. Write it as {quote(k[2], 40)}.", part.index)
            if op in ("delete", "replace"):
                for i in range(i1 + max(0, j2 - j1), i2):
                    k = line_kind(old_lines, i)
                    if k and k[0] == "heading":
                        err("heading-in-text", f"{where} no longer has the heading {quote(old_lines[i], 60)}. A suggestion can't remove a heading: put it back, or report a problem instead.", part.index)

        if ch.heading_after is not None:
            heading = ch.heading_after
            if not heading:
                err("heading-empty", f"The new heading of {where} is empty. Give the heading its new wording, or leave it as it is.", part.index)
            elif markup(heading) or block_kind(heading):
                err("heading-markup", f"The new heading of {where}, {quote(heading)}, has links or formatting. A heading can only be words: write it as plain words.", part.index)

    # -- applying to the files

    @staticmethod
    def apply_markdown(text: str, changes: list[tuple[Part, PartChange]]) -> str:
        lines = text.split("\n")
        edits = []
        for part, ch in changes:
            sec = find_section(text, part.section, part.n)
            a, b = core(lines, sec.start, sec.end)
            if ch.after != ch.before:
                new = ch.after.split("\n") if ch.after else []
                if a == b and new:  # an empty section: the text goes after its heading, set off by blank lines
                    new = ["", *new, ""] if sec.heading_line is not None else new
                    a = b = sec.start
                edits.append((a, b, new))
            if ch.heading_after is not None and sec.heading_line is not None:
                line = lines[sec.heading_line]
                edits.append((sec.heading_line, sec.heading_line + 1, [renamed_heading(line, ch.heading_after, sec.key)]))
        for a, b, new in sorted(edits, key=lambda e: e[0], reverse=True):
            lines[a:b] = new
        return "\n".join(lines)

    @staticmethod
    def apply_data(text: str, changes: list[tuple[Part, PartChange]]) -> str:
        """Each field's value replaced in place, in its own style. Take-up
        (scripts/take_up.py) writes main's files with it too."""
        try:
            root = YAML(typ="rt").compose(text)
            data = YAML(typ="safe", pure=True).load(text)
        except YAMLError as e:
            raise SourceError("This entry can't be changed by a suggestion just now: its source can't be read. Report a problem instead.") from e
        spans = []
        for part, ch in changes:
            keys, value = resolve(data, part.field)
            node, key_node = node_at(root, keys)
            if part.number:
                expected: Any = int(ch.after) if part.number == "int" else float(ch.after)
            else:
                expected = ch.after + value[len(value.rstrip("\n")) :]
            spans.append((node, key_node, expected, part))
        for node, key_node, expected, part in sorted(spans, key=lambda s: s[0].start_mark.index, reverse=True):
            a, b = node.start_mark.index, node.end_mark.index
            candidates = [str(expected)] if part.number else scalar_candidates(text, node, key_node, expected)
            # The whole document as it must read: only this field changed.
            keys = resolve(data, part.field)[0]
            want = copy.deepcopy(data)
            parent = want
            for k in keys[:-1]:
                parent = parent[k]
            parent[keys[-1]] = expected
            for candidate in candidates:
                new = text[:a] + candidate + text[b:]
                try:
                    got = YAML(typ="safe", pure=True).load(new)
                except (YAMLError, RecursionError):  # "[[[…" written plain is deeply nested
                    continue
                if same(got, want):
                    text, data = new, got
                    break
            else:
                raise SourceError(f"The new wording of “{part.label}” can't be saved as it is. Write it in plain sentences, and try again.")
        return text

    # -- the checks on the files

    def schema_validator(self, schema_path: Path):
        if schema_path not in self._validators:
            if self._registry is None:
                resources = []
                for p in (self.root / "books" / "lib" / "schemas").glob("*.json"):
                    contents = json.loads(p.read_text(encoding="utf-8"))
                    resources.append((p.resolve().as_uri(), referencing.Resource.from_contents(contents, default_specification=referencing.jsonschema.DRAFT202012)))
                self._registry = referencing.Registry().with_resources(resources)
            schema = {**json.loads(schema_path.read_text(encoding="utf-8")), "$id": schema_path.resolve().as_uri()}
            cls = jsonschema.validators.validator_for(schema, default=jsonschema.Draft202012Validator)
            self._validators[schema_path] = cls(schema, registry=self._registry)
        return self._validators[schema_path]

    def check_schema(self, path: str, original: str, text: str, changed: list[Part], err) -> None:
        """The changed file still fits its schema; each misfit told as what
        the part's value must be, by the part's label."""
        first = text.split("\n", 1)[0]
        m = re.match(r"^# yaml-language-server: \$schema=(\S+)", first)
        if not m:
            return
        schema_path = (self.root / path).parent / m.group(1)
        if not schema_path.exists():
            return
        data = YAML(typ="safe", pure=True).load(text)
        old = YAML(typ="safe", pure=True).load(original)
        for e in sorted(self.schema_validator(schema_path).iter_errors(data), key=lambda e: list(e.absolute_path)):
            keys = list(e.absolute_path)
            part = next((p for p in changed if (r := resolve(data, p.field)) and r[0] == keys), None)
            if part is None:  # inside a changed field, or around one
                part = next((p for p in changed if (r := resolve(data, p.field)) and r[0][: len(keys)] == keys), None)
            label = part.label if part else field_label(data, keys) if keys else "the entry"
            try:
                was = walk(old, keys)[-1] if keys else None
            except (KeyError, IndexError, TypeError):
                was = None
            err("schema", f"With this change, “{label}” {must_be(e, was)}. Change the new wording so that it fits, or report a problem instead.", part.index if part else None)

    # -- what is pointed out (warnings)

    def warn_glossary(self, draft: Draft, warn) -> None:
        seen = set()
        for ch in draft.changes:
            before = ch.before + "\n" + (ch.heading_before or "")
            after = ch.after + "\n" + (ch.heading_after if ch.heading_after is not None else (ch.heading_before or ""))
            for term in self.glossary:
                if term.line in seen:
                    continue
                hits = [w for w in term.words if term_count(w, after) < term_count(w, before)]
                if hits:
                    seen.add(term.line)
                    warn("glossary", f"“{ch.label}” changes or removes “{hits[0]}”, which the glossary says is right as written: “{term.line}” Make sure the change is meant. {POINTED_OUT}", ch.part)

    def warn_renamed(self, ed: Editable, draft: Draft, parts: dict[int, Part], warn) -> None:
        for ch in draft.changes:
            if ch.heading_after is None:
                continue
            p = parts[ch.part]
            # The heading's targets: the section's in every book that prints
            # it, or this one for a heading inside a field.
            refs = self.part_refs.get(part_key(p), []) if p.field is None else [ed.ref]
            pointing = sorted({r for t in refs for x in [t, *self.aliases.get(t, [])] for r in self.refs_in.get(x, []) if r not in refs})
            if not pointing:
                continue
            names = "; ".join(self.entry_name(r) for r in pointing)
            warn("renamed-referenced", f"Other text names “{ch.heading_before}”, which this suggestion renames “{ch.heading_after}”: {names}. Its pointers keep working, but their wording still names the old heading. {POINTED_OUT}", ch.part)

    def warn_shared(self, draft: Draft, parts: dict[int, Part], warn) -> None:
        groups: dict[tuple[str, ...], list[PartChange]] = defaultdict(list)
        for ch in draft.changes:
            groups[tuple(sorted(self.printed_by(parts[ch.part]), key=self.book_title))].append(ch)
        for books, chs in groups.items():
            if len(books) > 1:
                labels = ", ".join(f"“{c.label}”" for c in chs)
                names = ", ".join(self.book_title(b) for b in books[:-1]) + f" and {self.book_title(books[-1])}"
                warn("shared", f"The text of {labels} is printed in {len(books)} books: {names}. The change will appear in all of them. {POINTED_OUT}")


def walk(data: Any, keys: list[Any]) -> list[Any]:
    """The values along a field's path, the field's own last."""
    out = []
    for k in keys:
        data = data[k]
        out.append(data)
    return out


def same(a: Any, b: Any) -> bool:
    """Equal, and of the same types all the way down (1, 1.0 and True differ)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


KINDS = {"integer": "a whole number", "number": "a number", "string": "words", "boolean": "yes or no", "array": "a list", "object": "a set of values", "null": "empty"}


def must_be(e: jsonschema.ValidationError, was: Any) -> str:
    """What a value that doesn't fit its schema must be, in plain words."""
    value = e.instance
    isnt = f": {quote(str(value))} isn't" if isinstance(value, (str, int, float)) and not isinstance(value, bool) else ""
    v = e.validator_value
    if e.validator == "type":
        kinds = [v] if isinstance(v, str) else list(v)
        return f"must be {' or '.join(KINDS.get(k, k) for k in kinds)}{isnt}"
    if e.validator in ("pattern", "format"):
        like = f" like {quote(str(was))}" if isinstance(was, (str, int, float)) and not isinstance(was, bool) else " the way the books write it"
        return f"must be written{like}{isnt}"
    if e.validator in ("enum", "const"):
        options = v if e.validator == "enum" else [v]
        return f"must be one of {', '.join(quote(str(o)) for o in options)}{isnt}"
    if e.validator == "minLength":
        return "can't be empty"
    if e.validator == "maxLength":
        return f"must be at most {v} characters long"
    if e.validator in ("minimum", "exclusiveMinimum"):
        return f"must be {'at least' if e.validator == 'minimum' else 'more than'} {v}{isnt}"
    if e.validator in ("maximum", "exclusiveMaximum"):
        return f"must be {'at most' if e.validator == 'maximum' else 'less than'} {v}{isnt}"
    return "no longer fits the form the books need"


def could_be_plain(value: str) -> bool:
    """Whether a value might be written as a plain scalar: one that starts
    with a YAML indicator ("[[[…" would be read as deeply nested lists, slowly)
    or holds ": " or " #" is quoted instead."""
    if not value or value != value.strip() or ": " in value or " #" in value:
        return False
    if value[0] in "-?:":  # an indicator only before a space
        return len(value) > 1 and not value[1].isspace()
    return value[0] not in ",[]{}#&*!|>'\"%@`"


def scalar_candidates(text: str, node: Any, key_node: Any, value: str):
    """Ways to write a string where a scalar was, in the scalar's own style
    first: a block stays a block, a plain or quoted value stays so if it can."""
    style = node.style
    multiline = "\n" in value.rstrip("\n")
    a, b = node.start_mark.index, node.end_mark.index
    original = text[a:b]
    if style == '"':  # double-quoted stays so, its line breaks escaped
        yield json.dumps(value, ensure_ascii=False)
    if style in ("|", ">"):
        header = original.split("\n", 1)[0]
        body = original.split("\n", 1)[1] if "\n" in original else ""
        indent = next((len(line) - len(line.lstrip(" ")) for line in body.split("\n") if line.strip()), None)
        if indent is None:
            indent = (key_node.start_mark.column if key_node else node.start_mark.column) + 2
        trailing = body[len(body.rstrip("\n")) :] or "\n"
        chomp = "-" if "-" in header else "+" if "+" in header else ""
        yield block(value, indent, chomp, trailing)
    if not multiline:
        if style is None and could_be_plain(value):
            yield value
        if style in (None, "'"):
            yield "'" + value.replace("'", "''") + "'"
    if multiline and style not in ("|", ">"):
        indent = (key_node.start_mark.column if key_node else node.start_mark.column) + 2
        yield block(value, indent, "-", "" if text[b:].startswith("\n") else "\n")
    yield json.dumps(value, ensure_ascii=False)


def block(value: str, indent: int, chomp: str, trailing: str) -> str:
    """A literal block scalar, indented, ending with the original's line breaks."""
    lines = value.rstrip("\n").split("\n")
    body = "\n".join((" " * indent + line) if line else "" for line in lines)
    return f"|{chomp}\n{body}{trailing}"
