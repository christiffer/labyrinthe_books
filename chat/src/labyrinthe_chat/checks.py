"""Suggestions: a draft's checks before it can be sent (#562).

Pure: no network, no database. Both the contributor's MCP tools and the
suggest page use it (docs/architecture/suggestion_checks.md). It reads the
edition's source map (`sources.json`) and sources (`sources/`), which ship in
the rules index folder (scripts/source_map.py, #559):

- `Checker.editable_parts(ref)`: a target's parts (a data file's prose field,
  a Markdown file's section), labelled, with their current wording.
- `Checker.apply(ref, changes)`: the changes applied to the sources, as the
  new files and each part's before and after, with the checks' errors (the
  draft can't be sent) and warnings (sent with it).

A change to a data file replaces only that value's bytes in the file, in the
value's own style (a `|-` block stays a block), so the rest of the file is
untouched for Take-up. Every message is plain English, says where, and says
how to fix it.
"""

from __future__ import annotations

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

INCLUDE_LINE = re.compile(r"<!--\s*(?:include|power):.*?-->", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
LINK = re.compile(r"(!?)\[((?:[^\[\]\n]|\[[^\]\n]*\])*)\]\(([^()\s]*(?:\([^()\s]*\))?[^()\s]*)(?:\s+\"[^\"]*\")?\)")
HTML = re.compile(r"</?[A-Za-z][^<>]*>")
CODE = re.compile(r"(`+)[^`].*?\1", re.S)
REF = re.compile(r"\]\(#([^)\s]+)\)")


def markup(text: str) -> list[tuple[str, str]]:
    """The markup in a text beyond words, bold and italics: (kind, as written)."""
    out = []
    for kind, pattern in (("include", INCLUDE_LINE), ("comment", COMMENT)):
        out += [(kind, m.group(0)) for m in pattern.finditer(text)]
        text = pattern.sub(" ", text)
    for m in LINK.finditer(text):
        out.append(("image" if m.group(1) else "link", m.group(0)))
    text = LINK.sub(lambda m: f" {m.group(2)} ", text)
    out += [("html", m.group(0)) for m in HTML.finditer(text)]
    text = HTML.sub(" ", text)
    out += [("code", m.group(0)) for m in CODE.finditer(text)]
    return out


# Lines Markdown would make a block of their own, with how to escape each.
BLOCKS = [
    ("heading", re.compile(r"^( {0,3})(#{1,6})(?=[ \t]|$)"), "a heading"),
    ("list", re.compile(r"^( {0,3})([-+*])(?=[ \t]|$)"), "a list"),
    ("list", re.compile(r"^( {0,3})(\d{1,9}[.)])(?=[ \t]|$)"), "a numbered list"),
    ("quote", re.compile(r"^( {0,3})(>)"), "a quotation"),
    ("table", re.compile(r"^( {0,3})(\|)"), "a table"),
    ("code", re.compile(r"^( {0,3})(```|~~~)"), "a block of code"),
    ("rule", re.compile(r"^( {0,3})(=+|-+|\*+|_+)[ \t]*$"), "a heading or a line across the page"),
]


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
        out.append(Term([fold(w) for w in words if w], quote))
    return out


def fold(text: str) -> str:
    return text.replace("’", "'").replace("‘", "'").casefold()


def term_count(word: str, text: str) -> int:
    return len(re.findall(rf"(?<!\w){re.escape(word)}(?:s|es|'s)?(?!\w)", fold(text)))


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
    id: str  # "<file>#<field>" or "<file>#<section>" ("<file>#" for the text before the first heading)
    label: str
    file: str
    field: str | None
    section: str | None
    text: str  # the current wording, as Markdown
    heading: str | None  # a Markdown section's heading
    renameable: bool  # its heading may be renamed
    books: list[str] = field(default_factory=list)  # the books that print it


@dataclass
class Editable:
    ref: str
    title: str
    book: str
    layout: bool  # set into a chapter's layout: it can only be reported
    renameable: bool
    books: list[str]  # every book that prints its sources
    parts: list[Part]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Issue:
    level: Literal["error", "warning"]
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


def normalise_text(text: str) -> str:
    """A contributor's text as it is kept: Unix line ends, no spaces at the
    ends of lines, no blank lines around it."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip("\n")


def quote(text: str, limit: int = 60) -> str:
    text = " ".join(text.split())
    return f"“{text if len(text) <= limit else text[: limit - 1] + '…'}”"


class Checker:
    """The edition's sources and source map, from the rules index folder."""

    def __init__(self, index_dir: Path):
        self.dir = Path(index_dir)
        self.root = self.dir / "sources"
        self.map: dict[str, dict] = json.loads((self.dir / "sources.json").read_text(encoding="utf-8"))
        self.titles: dict[str, str] = {}
        self.entry_book: dict[str, str] = {}
        self.also_in: dict[str, list[str]] = {}
        self.targets: set[str] = set()
        with open(self.dir / "entries.jsonl", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    self.titles[e["ref"]] = e["title"]
                    self.entry_book[e["ref"]] = e["book"]
                    self.also_in[e["ref"]] = e.get("also_in", [])
                    self.targets.update([e["ref"], *e.get("aliases", [])])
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
        self.part_refs: dict[tuple[str, str | None], list[str]] = defaultdict(list)
        self.part_books: dict[tuple[str, str | None], set[str]] = defaultdict(set)
        for ref, rec in self.map.items():
            for p in rec["parts"]:
                key = (p["file"], p.get("field", p.get("section")))
                self.part_refs[key].append(ref)
                self.part_books[key].update([self.entry_book.get(ref, ref.split(":")[0]), *self.also_in.get(ref, [])])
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

    def editable_parts(self, ref: str) -> Editable:
        rec = self.map.get(ref)
        if rec is None:
            raise UnknownTarget(ref)
        parts = []
        data_cache: dict[str, Any] = {}
        for i, p in enumerate(rec["parts"]):
            text = self.read(p["file"])
            if "field" in p:
                if p["file"] not in data_cache:
                    data_cache[p["file"]] = YAML(typ="safe", pure=True).load(text)
                found = resolve(data_cache[p["file"]], p["field"])
                if found is None or not isinstance(found[1], str):
                    raise SourceError(f"{p['file']} has no text field {p['field']}")
                keys, value = found
                parts.append(Part(i, f"{p['file']}#{p['field']}", field_label(data_cache[p["file"]], keys), p["file"], p["field"], None, value.strip("\n"), None, False))
            else:
                sec = self.section(text, p["section"], p["file"])
                lines = text.split("\n")
                a, b = core(lines, sec.start, sec.end)
                label = TAG.sub("", sec.heading) if sec.heading else self.titles.get(ref, "Text")
                renameable = rec["renameable"] and sec.heading is not None
                parts.append(Part(i, f"{p['file']}#{p['section'] or ''}", label, p["file"], None, p["section"], "\n".join(lines[a:b]), sec.heading, renameable))
        seen = Counter(part.label for part in parts)
        n: Counter = Counter()
        for part in parts:
            part.books = sorted(self.printed_by(part))
            if seen[part.label] > 1:
                n[part.label] += 1
                part.label = f"{part.label} ({n[part.label]})"
        return Editable(ref, self.titles.get(ref, ref), self.entry_book.get(ref, ref.split(":")[0]), rec["layout"], rec["renameable"], rec["books"], parts)

    @staticmethod
    def section(text: str, key: str | None, path: str) -> Section:
        for sec in sections(text):
            if sec.key == key:
                return sec
        raise SourceError(f"{path} has no section {key}")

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
            after = normalise_text(c["text"]) if c.get("text") is not None else part.text
            heading_after = None
            if c.get("heading") is not None:
                heading_after = " ".join(str(c["heading"]).split())
                if not part.renameable:
                    what = "an entry's title" if part.field else "this heading"
                    err("not-renameable", f"“{part.label}” can't be renamed: {what} is part of how the books are put together. Change only its wording, or report a problem to suggest a new name.", part.index)
                    continue
                if heading_after == part.heading:
                    heading_after = None
            if after == part.text and heading_after is None:
                continue
            wanted[part.index] = PartChange(part.index, part.label, part.file, part.text, after, part.heading if heading_after else None, heading_after)
        draft.changes = [wanted[i] for i in sorted(wanted)]
        if not draft.changes and not draft.errors:
            err("no-change", f"This suggestion doesn't change anything in {name}: the new wording is the same as the old. Give the new wording of at least one part.")
        if not draft.changes:
            return draft

        parts = {p.index: p for p in ed.parts}
        for ch in draft.changes:
            self.check_text(parts[ch.part], ch, err)

        # The new files.
        by_file: dict[str, list[PartChange]] = defaultdict(list)
        for ch in draft.changes:
            by_file[ch.file].append(ch)
        renames: dict[str, tuple[str, str]] = {}  # book:old slug -> (book, new slug)
        for path, chs in by_file.items():
            original = self.read(path)
            draft.originals[path] = original
            try:
                if path.endswith(".md"):
                    new = self.apply_markdown(original, [(parts[c.part], c) for c in chs])
                else:
                    new = self.apply_data(original, [(parts[c.part], c) for c in chs])
            except SourceError as e:
                err("unreadable", f"{e} Write the text in plain sentences, and try again.")
                continue
            draft.files[path] = new
            if path.endswith(".yaml"):
                self.check_schema(path, new, err)
            for c in chs:  # a renamed heading's target moves, unless it has an id of its own
                p = parts[c.part]
                if c.heading_after is None:
                    continue
                line = original.split("\n")[self.section(original, p.section, path).heading_line]
                h = HTML_HEADING.match(line)
                new_key = h.group(2) if h and h.group(2) else slug(TAG.sub("", c.heading_after))
                if new_key != p.section:
                    for t in self.part_refs.get((path, p.section), []):
                        renames[t] = (t.split(":")[0], new_key)

        self.check_refs(ed, draft, parts, renames, err)
        self.warn_glossary(draft, warn)
        self.warn_renamed(ed, draft, parts, renames, warn)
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

    # -- the checks on a part's words

    def check_text(self, part: Part, ch: PartChange, err) -> None:
        where = f"“{part.label}”"
        before, after = markup(ch.before), markup(ch.after)
        old, new = Counter(before), Counter(after)
        removed, added = old - new, new - old
        kept_kinds = {"link": "link", "image": "picture", "html": "markup", "include": "include line", "comment": "comment", "code": "code"}
        for (kind, text), n in removed.items():
            code = {"include": "include-changed", "link": "link-changed", "image": "link-changed"}.get(kind, "html-changed")
            err(code, f"The {kept_kinds[kind]} {quote(text, 200)} in {where} was changed or removed. It must stay exactly as it is: put it back as it was. To suggest a change to it, report a problem instead.", part.index)
        changed_kinds = Counter(k for (k, _), n in removed.items() for _ in range(n))
        for (kind, text), n in added.items():
            if changed_kinds[kind] > 0 and kind in ("link", "image", "html", "include", "comment"):
                changed_kinds[kind] -= 1  # the other side of a changed one, reported above
                continue
            msg = {
                "link": f"{where} has a new link, {quote(text)}. A suggestion can change only words, bold and italics: write the words without the link, and say in your note what it should point to.",
                "image": f"{where} has a new picture, {quote(text)}. A suggestion can change only words, bold and italics: leave the picture out, and describe it in your note.",
                "include": f"{where} has a new include line, {quote(text)}. Only the rules committee can share text between books: leave the line out, and say in your note what should be included.",
                "comment": f"{where} has a new comment, {quote(text)}. Comments aren't printed: leave it out, and put what it says in your note.",
                "html": f"{where} has new markup, {quote(text)}. A suggestion can change only words, bold and italics: write the words without it.",
                "code": f"{where} has new code formatting, {quote(text)}. A suggestion can change only words, bold and italics: write the words without the backticks.",
            }[kind]
            err("new-" + kind, msg, part.index)

        # A line that starts a block (a list item, a heading…) where the old
        # text had none: a list item already there may be reworded.
        old_lines, new_lines = ch.before.split("\n"), ch.after.split("\n")
        ops = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes()
        for op, i1, i2, j1, j2 in ops:
            if op == "equal":
                continue
            for j in range(j1, j2):
                k = block_kind(new_lines[j])
                was = block_kind(old_lines[i1 + j - j1]) if op == "replace" and i1 + j - j1 < i2 else None
                if k and (was is None or was[0] != k[0]):
                    kind, shows, escaped = k
                    line = new_lines[j]
                    err("trap", f"Line {j + 1} of {where} starts with {quote(line, 40)}, which the books would show as {shows}. Write it as {quote(escaped, 40)}.", part.index)

        if ch.heading_after is not None:
            heading = ch.heading_after
            if not heading:
                err("heading-empty", f"The new heading of {where} is empty. Give the heading its new wording, or leave it as it is.", part.index)
            elif markup(heading):
                err("heading-markup", f"The new heading of {where}, {quote(heading)}, has links or markup. A heading can only be words: write it as plain words.", part.index)

        growth = len(ch.after) - len(ch.before)
        if growth > MAX_GROWTH:
            err("too-long", f"{where} grows by {growth:,} characters, more than the {MAX_GROWTH:,} one suggestion may add to a part. Split it into smaller suggestions, or report a problem to propose a longer rewrite.", part.index)

    # -- applying to the files

    @staticmethod
    def apply_markdown(text: str, changes: list[tuple[Part, PartChange]]) -> str:
        lines = text.split("\n")
        secs = sections(text)
        edits = []
        for part, ch in changes:
            sec = next(s for s in secs if s.key == part.section)
            a, b = core(lines, sec.start, sec.end)
            new = ch.after.split("\n") if ch.after else []
            if a == b and new:  # an empty section: the text goes after its heading, set off by blank lines
                new = ["", *new, ""] if sec.heading_line is not None else new
                a = b = sec.start
            edits.append((a, b, new))
            if ch.heading_after is not None and sec.heading_line is not None:
                line = lines[sec.heading_line]
                m = HEADING.match(line) or HTML_HEADING.match(line)
                g = 2 if HEADING.match(line) else 3
                edits.append((sec.heading_line, sec.heading_line + 1, [line[: m.start(g)] + ch.heading_after + line[m.end(g) :]]))
        for a, b, new in sorted(edits, key=lambda e: e[0], reverse=True):
            lines[a:b] = new
        return "\n".join(lines)

    def apply_data(self, text: str, changes: list[tuple[Part, PartChange]]) -> str:
        """Each field's value replaced in place, in its own style."""
        try:
            root = YAML(typ="rt").compose(text)
            data = YAML(typ="safe", pure=True).load(text)
        except YAMLError as e:
            raise SourceError(f"The source can't be read: {e}") from e
        spans = []
        for part, ch in changes:
            keys, value = resolve(data, part.field)
            node, key_node = node_at(root, keys)
            suffix = value[len(value.rstrip("\n")) :]
            spans.append((node, key_node, keys, ch.after + suffix, part))
        for node, key_node, keys, expected, part in sorted(spans, key=lambda s: s[0].start_mark.index, reverse=True):
            a, b = node.start_mark.index, node.end_mark.index
            for candidate in scalar_candidates(text, node, key_node, expected):
                new = text[:a] + candidate + text[b:]
                try:
                    got = resolve(YAML(typ="safe", pure=True).load(new), part.field)
                except YAMLError:
                    continue
                if got is not None and got[1] == expected:
                    text = new
                    break
            else:
                raise SourceError(f"The new wording of “{part.label}” can't be written into {part.file}.")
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

    def check_schema(self, path: str, text: str, err) -> None:
        first = text.split("\n", 1)[0]
        m = re.match(r"^# yaml-language-server: \$schema=(\S+)", first)
        if not m:
            return
        schema_path = (self.root / path).parent / m.group(1)
        if not schema_path.exists():
            return
        data = YAML(typ="safe", pure=True).load(text)
        for e in sorted(self.schema_validator(schema_path).iter_errors(data), key=lambda e: list(e.absolute_path)):
            where = "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in e.absolute_path).lstrip(".") or "the entry"
            err("schema", f"With this change, {path} no longer fits the form of a {schema_path.name.removesuffix('.schema.json')} entry: at {where}, {e.message}. Change the new wording so that it fits (an empty part, for one, isn't allowed), or report a problem instead.")

    def check_refs(self, ed: Editable, draft: Draft, parts: dict[int, Part], renames: dict[str, tuple[str, str]], err) -> None:
        """Every reference in a changed part still leads somewhere, in every
        book that prints it (a same-book link in shared text must resolve in
        each one)."""
        targets = (self.targets - set(renames)) | {f"{b}:{s}" for b, s in renames.values()}
        for ch in draft.changes:
            kept = Counter(m.group(1) for m in REF.finditer(ch.before))
            for m in REF.finditer(ch.after):
                if not kept[m.group(1)]:
                    continue  # a new or changed link: an error of its own
                kept[m.group(1)] -= 1
                target = m.group(1)
                books = [target.split(":")[0]] if ":" in target else sorted(self.printed_by(parts[ch.part]) or {ed.book})
                for b in books:
                    ref = target if ":" in target else f"{b}:{target}"
                    if ref in targets or b not in self.book_titles:
                        continue  # a book not in the repository yet prints it as text
                    if ref in renames:
                        why = " This suggestion renames that heading, so its link would no longer lead anywhere. Keep the heading's wording, or report a problem to have the links changed with it."
                    else:
                        why = " Put the link back as it was."
                    err("broken-ref", f"The reference to “#{target}” in “{ch.label}” would lead nowhere in {self.book_title(b)}.{why}", ch.part)

    # -- warnings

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
                    warn("glossary", f"“{ch.label}” changes or removes “{hits[0]}”, which the glossary says is right as written: “{term.line}” Make sure the change is meant; it will be sent with this warning.", ch.part)

    def warn_renamed(self, ed: Editable, draft: Draft, parts: dict[int, Part], renames: dict[str, tuple[str, str]], warn) -> None:
        for ch in draft.changes:
            if ch.heading_after is None:
                continue
            p = parts[ch.part]
            refs = self.part_refs.get((p.file, p.section), [])
            pointing = sorted({r for t in refs for r in self.refs_in.get(t, []) if r not in refs})
            if not pointing:
                continue
            names = "; ".join(self.entry_name(r) for r in pointing)
            moved = any(t in renames for t in refs)
            effect = "Their links would stop working until the committee updates them" if moved else "Their links still lead here, but may name the old heading"
            warn("renamed-referenced", f"Other text points to “{ch.heading_before}”, which this suggestion renames “{ch.heading_after}”: {names}. {effect}; it will be sent with this warning.", ch.part)

    def printed_by(self, part: Part) -> set[str]:
        """The books that print a part."""
        return self.part_books.get((part.file, part.field if part.field is not None else part.section), set())

    def warn_shared(self, draft: Draft, parts: dict[int, Part], warn) -> None:
        groups: dict[tuple[str, ...], list[PartChange]] = defaultdict(list)
        for ch in draft.changes:
            groups[tuple(sorted(self.printed_by(parts[ch.part]), key=self.book_title))].append(ch)
        for books, chs in groups.items():
            if len(books) > 1:
                labels = ", ".join(f"“{c.label}”" for c in chs)
                names = ", ".join(self.book_title(b) for b in books[:-1]) + f" and {self.book_title(books[-1])}"
                warn("shared", f"The text of {labels} is printed in {len(books)} books: {names}. The change will appear in all of them.")


def scalar_candidates(text: str, node: Any, key_node: Any, value: str):
    """Ways to write a string where a scalar was, in the scalar's own style
    first: a block stays a block, a plain or quoted value stays so if it can."""
    style = node.style
    multiline = "\n" in value.rstrip("\n")
    a, b = node.start_mark.index, node.end_mark.index
    original = text[a:b]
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
        if style is None:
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
