"""Requests: a suggestion or a problem report, filed as a GitHub issue
(docs/architecture/requests.md, #560). The chat server writes them and Take-up
reads them, so the format is defined here, once.

An issue's body is readable without any tool: who sent it, the passage, the
edition, the wording before and after as a diff, the checks' warnings and the
contributor's note. It ends with a hidden block, an HTML comment holding the
same request as JSON, which `parse` reads back:

    <!-- labyrinthe-request
    {"version": 1, "kind": "suggestion", "ref": "wizards-grimoire:teleport", ...}
    -->

Everything a contributor writes is untrusted: it can't close the comment
(every ">" in the JSON is written "\\u003e"), leave the diff's code fence (the
fence is longer than any run of backticks in it), hide the rest of the body
(no raw HTML in the readable part), pass for the body's own sections (the note
is quoted) or mention anyone. Text with a carriage return, a control or a
bidirectional override is refused, so what the diff shows is what the data
holds. The note and the credit show as plain text (product filing 7): every
Markdown character is escaped, indentation can't make a code block, and
nothing links: "#123", "owner/repo#123", "GH-123", "https://" and "www."
are broken with a zero-width space, as "@" is. The block is only read at the very end of the body. The body stays
under GitHub's limit: the readable diff (then the note) is cut, never the
JSON. No email address is ever part of a request: the credit is the name the
contributor chose.

Anyone can write a block into an issue by hand: trust a parsed request only
from an issue the Labyrinthe suggestions bot opened (Take-up and the release
notes check the issue's author).

Standard library only.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field

VERSION = 1
SUGGESTION = "suggestion"
PROBLEM = "problem report"
KINDS = (SUGGESTION, PROBLEM)
SOURCES = ("chat", "site")

# GitHub refuses an issue body longer than this. Counted in UTF-16 code units,
# which is never less than the characters GitHub counts.
MAX_BODY = 65536
MAX_TITLE = 256

MARKER = "labyrinthe-request"
# The block is the body's last thing, its JSON on one line (json.dumps writes
# newlines inside strings as "\\n"), so a marker in a contributor's wording,
# earlier in the body, is never taken for it.
_BLOCK = re.compile(r"<!-- " + MARKER + r"\n([^\n]*)\n-->\s*\Z")
_BOOK = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# A target of the rules index: <book>:<slug>, <book>:<slug>~n for a repeated
# title, or an entry's own id; a slug keeps letters other than ASCII ("½").
_REF = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*):[^\s:]+")
# Characters a contributor's text can't hold: controls other than tab and
# newline (a lone "\r" ends a Markdown line, so the diff would show what the
# data doesn't hold), and bidirectional overrides and isolates.
_BAD = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069]")
MAX_BOOKS = 40
MAX_NOTE = 20000
_FILE = re.compile(r"books/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+")
# A data file's field: keys joined by "." and list items as "[n]"; a key may
# hold single spaces ("stats.Available To").
_FIELD = re.compile(r"[A-Za-z0-9_.\[\]-]+(?: [A-Za-z0-9_.\[\]-]+)*")
# A Markdown file's section, as the source map names it: its heading's id or
# slug (letters other than ASCII kept), "~n" for the nth of a repeated
# heading, or "" for the text before the first heading.
_SECTION = re.compile(r"(?:[\w.-]+(?:~\d+)?)?")
MAX_HEADING = 500
_URL = re.compile(r"https?://[^\s()<>\[\]`\"']+")
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
MAX_ALSO = 10
# A draft's idempotency key: random, so that the App's issue for a draft can
# be found when a timeout left it unknown whether GitHub took it.
_KEY = re.compile(r"[A-Za-z0-9_-]{0,64}")
ZWSP = "​"

CUT_NOTE = "*(Cut to fit an issue: the whole wording is in the request's data.)*"


class RequestError(ValueError):
    """A request that can't be written or read: invalid, or too big."""


@dataclass
class Change:
    """One field of a data file, or one section of a Markdown file, its
    wording before and after; and, for a renamed heading (a Markdown
    section's, or one inside a data field's prose), the heading before and
    after (both or neither). A data field's `before`/`after` already hold a
    heading renamed inside it; a Markdown section's are its body only."""

    file: str  # root-relative: books/<book>/data/….yaml (or text/….md)
    field: str  # a data file's field (description, levels[2].description…); a Markdown section's key, key~n, or ""
    before: str
    after: str
    heading_before: str | None = None
    heading_after: str | None = None


@dataclass
class Passage:
    """Another passage a report is about (product reporting_problems 1: the
    passages of two books that disagree)."""

    ref: str
    entry_title: str
    book_title: str
    url: str


@dataclass
class Request:
    kind: str  # SUGGESTION or PROBLEM
    ref: str  # the passage: <book>:<slug>
    entry_title: str
    book_title: str
    url: str  # the passage on the site
    edition: str  # the release it was read in: v26.12.1
    commit: str  # that release's commit
    source: str  # "chat" or "site"
    credit: str = ""  # the name the contributor chose; never an address
    note: str = ""  # why (a suggestion) or what is wrong (a report)
    warnings: list[str] = field(default_factory=list)  # the checks' warnings
    changes: list[Change] = field(default_factory=list)  # none in a report
    books: list[str] = field(default_factory=list)  # more books it is about
    also: list[Passage] = field(default_factory=list)  # more passages it is about (a report)
    draft_key: str = ""  # the draft's idempotency key (contribute/filing.py)

    @property
    def book(self) -> str:
        return self.ref.split(":", 1)[0]


_STRINGS = ("kind", "ref", "entry_title", "book_title", "url", "edition", "commit", "source", "credit", "note", "draft_key")


def _check_text(name: str, value: object) -> None:
    if not isinstance(value, str):
        raise RequestError(f"{name} must be text")
    if _BAD.search(value):
        raise RequestError(f"{name} holds a control character or a bidirectional override")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise RequestError(f"{name} isn't valid Unicode") from None


def validate(request: Request) -> None:
    """Raise RequestError if the request can't be filed as it is."""
    r = request
    for name in _STRINGS:
        _check_text(name, getattr(r, name))
    for name in ("warnings", "changes", "books", "also"):
        if not isinstance(getattr(r, name), list):
            raise RequestError(f"{name} must be a list")
    for w in r.warnings:
        _check_text("a warning", w)
    for b in r.books:
        _check_text("a book", b)
    if len(r.also) > MAX_ALSO:
        raise RequestError(f"a request is about at most {MAX_ALSO} more passages")
    for p in r.also:
        if not isinstance(p, Passage):
            raise RequestError("another passage must be a ref, its titles and its link")
        for name in ("ref", "entry_title", "book_title", "url"):
            _check_text(name, getattr(p, name))
        if not _REF.fullmatch(p.ref):
            raise RequestError(f"ref must be <book>:<slug>, not {p.ref!r}")
        if "\n" in p.entry_title or "\n" in p.book_title:
            raise RequestError("a passage's titles are one line each")
    if not _KEY.fullmatch(r.draft_key):
        raise RequestError("draft_key is letters, digits, - and _, 64 at most")
    for c in r.changes:
        if not isinstance(c, Change):
            raise RequestError("a change must be a file, a field and its wording")
        for name in ("file", "field", "before", "after"):
            _check_text(name, getattr(c, name))
        if (c.heading_before is None) != (c.heading_after is None):
            raise RequestError("a renamed heading has its wording before and after, or neither")
        for name in ("heading_before", "heading_after"):
            value = getattr(c, name)
            if value is not None:
                _check_text(name, value)
                if "\n" in value or len(value) > MAX_HEADING:
                    raise RequestError(f"{name} must be one line of at most {MAX_HEADING} characters")
    if len(r.books) > MAX_BOOKS:
        raise RequestError(f"a request is about at most {MAX_BOOKS} books")
    if len(r.note) > MAX_NOTE:
        raise RequestError(f"the note is longer than {MAX_NOTE} characters")
    if r.kind not in KINDS:
        raise RequestError(f"kind must be one of {KINDS}, not {r.kind!r}")
    if r.source not in SOURCES:
        raise RequestError(f"source must be one of {SOURCES}, not {r.source!r}")
    if not _REF.fullmatch(r.ref):
        raise RequestError(f"ref must be <book>:<slug>, not {r.ref!r}")
    for book in r.books:
        if not _BOOK.fullmatch(book):
            raise RequestError(f"not a book folder: {book!r}")
    for name in ("entry_title", "book_title", "edition", "commit", "credit"):
        if not getattr(r, name).strip():
            raise RequestError(f"{name} is empty")
    if r.kind == SUGGESTION and not r.changes:
        raise RequestError("a suggestion changes at least one field")
    if r.kind == PROBLEM and r.changes:
        raise RequestError("a problem report has no changes")
    for c in r.changes:
        if not _FILE.fullmatch(c.file) or ".." in c.file.split("/"):
            raise RequestError(f"not a book file: {c.file!r}")
        if c.file.endswith(".md"):
            if not _SECTION.fullmatch(c.field):
                raise RequestError(f"not a section: {c.field!r}")
        elif not _FIELD.fullmatch(c.field):
            raise RequestError(f"not a field: {c.field!r}")
    if "\n" in r.credit or _EMAIL.search(r.credit):
        raise RequestError("the credit is a name, never an address")


def labels(request: Request) -> list[str]:
    """The kind, then `book: <book>` for the passage's book and every other
    book the request is about, each once, in order."""
    books = sorted({request.book, *request.books, *(p.ref.split(":", 1)[0] for p in request.also)})
    return [request.kind, *(f"book: {b}" for b in books)]


def title(request: Request) -> str:
    prefix = "Suggestion" if request.kind == SUGGESTION else "Problem"
    entry, book = _line(request.entry_title), _line(request.book_title)
    t = f"{prefix}: {entry} ({book})"
    if len(t) > MAX_TITLE:
        room = MAX_TITLE - len(f"{prefix}: … ({book})")
        t = f"{prefix}: {entry[: max(room, 0)]}… ({book})"[:MAX_TITLE]
    return t


def render(request: Request) -> tuple[str, str, list[str]]:
    """The issue's title, body and labels. Raises RequestError for an invalid
    request, or one whose data alone wouldn't fit in an issue."""
    validate(request)
    block = _block(request)
    if _size(block) + 2 > MAX_BODY:
        raise RequestError("the request is too big to file as an issue")

    head = _header(request)
    checks = ""
    if request.warnings:
        checks = "### Checks\n" + "".join(f"- ⚠ {_inline(w)}\n" for w in request.warnings)
    heading = "### Why" if request.kind == SUGGESTION else "### Problem"

    def assemble(diff: str, note: str) -> str:
        parts = [head, diff, checks, f"{heading}\n{note}" if note else "", block]
        return "\n".join(p.rstrip("\n") + "\n" for p in parts if p)

    note = _text(request.note)
    diff = _wording(request.changes)
    body = assemble(diff, note)
    if _size(body) <= MAX_BODY:
        return title(request), body, labels(request)

    # Too long: cut the diff to what fits beside the note, then, if the note
    # alone is too long, drop the diff to its notice and cut the note.
    fixed = _size(assemble("", note))
    if fixed + _size(CUT_NOTE) + 64 <= MAX_BODY:
        diff = _wording(request.changes, budget=MAX_BODY - fixed - 2)
        return title(request), assemble(diff, note), labels(request)
    diff = "### Wording\n" + CUT_NOTE + "\n" if request.changes else ""
    budget = MAX_BODY - _size(assemble(diff, "")) - _size(heading) - _size(CUT_NOTE) - 8
    raw = request.note
    while True:
        cut = _text(raw) + "\n\n" + CUT_NOTE
        if _size(cut) <= budget or not raw:
            break
        # Escaping makes the text longer ("@" is 8 units), so shrink in
        # proportion, and by one at least.
        raw = raw[: min(len(raw) - 1, len(raw) * budget // _size(cut))]
    body = assemble(diff, cut)
    if _size(body) > MAX_BODY:  # only the header and checks are left to blame
        raise RequestError("the request is too big to file as an issue")
    return title(request), body, labels(request)


def parse(body: str) -> Request | None:
    """The request in an issue's hidden block, or None if it has none (an
    issue filed by hand). Only a block at the very end of the body counts:
    the module writes it there, after anything a contributor wrote. Raises
    RequestError for a block that is broken or of an unknown version.

    Anyone can write a block by hand: trust it only from an issue the
    Labyrinthe suggestions bot opened."""
    block = _BLOCK.search(body.replace("\r\n", "\n"))
    if not block:
        return None
    try:
        data = json.loads(block.group(1))
    except json.JSONDecodeError as e:
        raise RequestError(f"the request's data isn't JSON: {e}") from None
    if not isinstance(data, dict) or data.get("version") != VERSION:
        raise RequestError(f"not a version {VERSION} request")
    try:
        changes, also = data.get("changes", []), data.get("also", [])
        for name, items in (("changes", changes), ("also", also)):
            if not isinstance(items, list) or not all(isinstance(c, dict) for c in items):
                raise TypeError(f"{name} must be a list of objects")
        known = Request.__dataclass_fields__.keys() - {"changes", "also"}
        request = Request(
            changes=[Change(**c) for c in changes],
            also=[Passage(**p) for p in also],
            **{k: v for k, v in data.items() if k in known},
        )
    except TypeError as e:
        raise RequestError(f"the request's data is incomplete: {e}") from None
    validate(request)
    return request


def _block(request: Request) -> str:
    data = {"version": VERSION, **asdict(request)}
    text = json.dumps(data, ensure_ascii=False, separators=(", ", ": "))
    # ">" only occurs inside JSON strings, where > means the same, and an
    # HTML comment can't end without one ("-->", "--!>").
    text = text.replace(">", "\\u003e")
    return f"<!-- {MARKER}\n{text}\n-->"


def _header(r: Request) -> str:
    by = "Suggested by" if r.kind == SUGGESTION else "Reported by"
    parts = [f"**{by}** {_inline(r.credit)}", f"**Passage** {_passage(r.entry_title, r.url, r.book_title)}"]
    if r.also:
        parts.append("**Also** " + "; ".join(_passage(p.entry_title, p.url, p.book_title) for p in r.also))
    parts += [f"**Edition** {_inline(r.edition)}", f"**From** {r.source}"]
    return " · ".join(parts)


def _passage(entry_title: str, url: str, book_title: str) -> str:
    entry = _inline(entry_title)
    link = f"[{entry}]({url})" if _URL.fullmatch(url) else entry
    return f"{link} in *{_inline(book_title)}*"


def _diff(c: Change) -> tuple[str, str, list[str]]:
    """A change's caption, the fence for its diff and the diff's lines. The
    fence is longer than any run of backticks inside, and every line starts
    with "-" or "+", so nothing a contributor wrote can close it."""
    lines = []
    if c.heading_before is not None:
        lines += [f"- Heading: {c.heading_before}".rstrip(), f"+ Heading: {c.heading_after}".rstrip()]
    if c.before != c.after or c.heading_before is None:
        lines += [f"- {x}".rstrip() for x in c.before.split("\n")]
        lines += [f"+ {x}".rstrip() for x in c.after.split("\n")]
    fence = "`" * max(3, _longest_backticks("\n".join(lines)) + 1)
    where = _inline(c.field) if c.field else "The text before the first heading"
    return f"**{where}** in `{c.file}`", fence, lines


def _wording(changes: list[Change], budget: int | None = None) -> str:
    """The diff of each change. With a budget, as many lines as fit, then a
    notice that the rest is cut."""
    if not changes:
        return ""
    out = ["### Wording"]
    for c in changes:
        caption, fence, lines = _diff(c)
        out.append("\n".join([caption, fence + "diff", *lines, fence]))
    text = "\n".join(out) + "\n"
    if budget is None or _size(text) <= budget:
        return text

    # Whole changes while they fit, then the lines of the one that doesn't.
    kept = ["### Wording"]
    room = budget - _size("### Wording\n") - _size(CUT_NOTE) - 2
    for c in changes:
        caption, fence, lines = _diff(c)
        overhead = _size(caption) + 2 * _size(fence) + _size("diff") + 4
        if overhead >= room:
            break
        shown, used = [], overhead
        for line in lines:
            if used + _size(line) + 1 > room:
                space = room - used - 2
                if space > 0:
                    shown.append(line[:space])
                break
            shown.append(line)
            used += _size(line) + 1
        kept.append("\n".join([caption, fence + "diff", *shown, fence]))
        room -= used + 1
        if len(shown) < len(lines):
            break
    kept.append(CUT_NOTE)
    return "\n".join(kept) + "\n"


def _longest_backticks(text: str) -> int:
    return max((len(m) for m in re.findall(r"`+", text)), default=0)


def _unlink(text: str) -> str:
    """Text that links nowhere on GitHub: a zero-width space breaks an issue
    reference ("#123", "owner/repo#123", "GH-123") and a bare link
    ("https://", "www.")."""
    text = re.sub(r"(?i)(#|\bgh-)(?=\d)", lambda m: m.group(1) + ZWSP, text)
    text = re.sub(r":(?=//)", ":" + ZWSP, text)
    return re.sub(r"(?i)\b(www)\.", lambda m: m.group(1) + ZWSP + ".", text)


# Markdown's inline characters ("&", "<" and ">" are written as entities).
_PUNCT = re.compile(r"([\\`*_\[\]()#|~!])")
# What starts a list, a heading underline or a rule at a line's start.
_BLOCK_START = re.compile(r"^([-+=]|\d+(?=[.)]))")


def _plain(text: str) -> str:
    """A contributor's text as plain text inside Markdown: no emphasis, link,
    image, code, heading or table, and no raw HTML, mention or autolink."""
    return _escape_html(_PUNCT.sub(r"\\\1", _unlink(text)))


def _escape_html(text: str) -> str:
    # No raw HTML (a "<!--" would hide the rest of the body), and no mentions:
    # a zero-width space after "@" keeps GitHub from notifying anyone.
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("@", "@&#8203;")


def _text(text: str) -> str:
    """A contributor's note, for a section of its own: quoted, each line as
    plain text (`_plain`, and no list, rule or heading underline at its
    start), its indentation as no-break spaces, which Markdown doesn't take
    for a code block."""

    def line(raw: str) -> str:
        raw = raw.rstrip()
        body = raw.lstrip(" \t")
        indent = " " * len(raw[: len(raw) - len(body)].expandtabs(4))
        body = _BLOCK_START.sub(lambda m: m.group(1) + "\\" if m.group(1)[0].isdigit() else "\\" + m.group(1), _plain(body))
        return f"> {indent}{body}".rstrip()

    return "\n".join(line(x) for x in text.strip().split("\n"))


def _line(text: str) -> str:
    return " ".join(text.split())


def _inline(text: str) -> str:
    """Text on one line, inside other Markdown, as plain text (`_plain`)."""
    return _plain(_line(text))


def _size(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2
