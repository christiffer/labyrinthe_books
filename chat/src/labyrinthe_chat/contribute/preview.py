"""The suggest page's preview: a part's Markdown as HTML, by the books' rules
(CLAUDE.md, Data files; `books/lib/markdown.typ`): a blank line starts a
paragraph, a single newline is a soft break and a line ending in `\\` a
hard one, `**bold**` and `*italic*` (or `__`, `_`), backslash escapes, no
smart quotes and no raw HTML.

It renders what a suggestion can hold: words, bold and italics, and what a
suggestion keeps as it is (links to other passages, runes, shared text,
headings, lists already there). It is a preview, not the books' renderer:
everything else is shown as the text it is. Every character the contributor
wrote is escaped. Linear in the text's length: no pattern has nested
unbounded runs, and emphasis is paired with a stack.
"""

from __future__ import annotations

import html
import re

h = html.escape

# One token at a time: an escape, a run of emphasis marks, a link, a rune, a
# line break tag, or any other tag (shown as text).
TOKEN = re.compile(
    r"\\(?P<esc>[!-/:-@\[-`{-~])"
    r"|(?P<run>\*+|_+)"
    r"|\[(?P<words>[^\[\]\n]*)\]\((?P<target>[^()\s]*)\)"
    r'|<glyph\b(?P<attrs>[^<>]*)>(?P<glyph>[^<>]*)</glyph>'
)
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")
HTML_HEADING = re.compile(r'^<h([1-6])\b[^<>]*>([^<>]*)</h\1>\s*$')
SHARED = re.compile(r"^<!--\s*(include|power):[^<>]*-->\s*$")
ITEM = re.compile(r"^(?:[-+*]|\d{1,9}[.)])[ \t]+")
ORDERED = re.compile(r"^\d")

TAGS = {"**": "strong", "__": "strong", "*": "em", "_": "em"}


def _flanks(text: str, start: int, end: int) -> tuple[bool, bool]:
    """Whether a run of marks can open and close emphasis (simplified
    CommonMark): it opens before a non-space and closes after one; `_`
    inside a word does neither."""
    before = text[start - 1] if start > 0 else " "
    after = text[end] if end < len(text) else " "
    can_open, can_close = not after.isspace(), not before.isspace()
    if text[start] == "_" and before.isalnum() and after.isalnum():
        return False, False
    return can_open, can_close


def inline(text: str) -> str:
    out: list[str] = []
    stack: list[tuple[str, int]] = []  # open marks: (mark, its place in out)
    where: dict[str, list[int]] = {}  # each mark's places in the stack
    pos = 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            out.append(h(text[pos : m.start()]))
        pos = m.end()
        if m.group("esc") is not None:
            out.append(h(m.group("esc")))
        elif m.group("run") is not None:
            run = m.group("run")
            can_open, can_close = _flanks(text, m.start(), m.end())
            char, n = run[0], len(run)
            pieces = [char * 2] * (n // 2) + [char] * (n % 2)
            if can_close and not can_open:
                pieces.reverse()
            for mark in pieces:
                if can_close and where.get(mark):
                    found = where[mark][-1]
                    at = stack[found][1]
                    for opened, _ in stack[found:]:  # marks opened inside it stay text
                        where[opened].pop()
                    del stack[found:]
                    out[at] = f"<{TAGS[mark]}>"
                    out.append(f"</{TAGS[mark]}>")
                elif can_open:
                    where.setdefault(mark, []).append(len(stack))
                    stack.append((mark, len(out)))
                    out.append(h(mark))
                else:
                    out.append(h(mark))
        elif m.group("words") is not None:
            out.append(f'<span class="ref">{inline(m.group("words"))}</span>')
        else:
            out.append(f'<span class="glyph">{h(m.group("glyph"))}</span>')
    out.append(h(text[pos:]))
    return "".join(out)


def _lines(lines: list[str]) -> str:
    """A paragraph's lines: a soft break between them, a hard one after `\\`."""
    parts = []
    for i, line in enumerate(lines):
        last = i == len(lines) - 1
        if line.endswith("\\") and not line.endswith("\\\\") and not last:
            parts.append(inline(line[:-1]) + "<br>")
        else:
            parts.append(inline(line) + ("" if last else "\n"))
    return "".join(parts)


def _block(lines: list[str]) -> str:
    first = lines[0]
    if ITEM.match(first):
        items: list[list[str]] = []
        for line in lines:
            m = ITEM.match(line)
            if m:
                items.append([line[m.end() :]])
            else:
                items[-1].append(line.strip())
        tag = "ol" if ORDERED.match(first) else "ul"
        return f"<{tag}>" + "".join(f"<li>{_lines(i)}</li>" for i in items) + f"</{tag}>"
    return f"<p>{_lines([line.strip() for line in lines])}</p>"


def render(text: str) -> str:
    """A part's Markdown as an HTML fragment."""
    out: list[str] = []
    para: list[str] = []

    def flush() -> None:
        if para:
            out.append(_block(para))
            para.clear()

    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not line.strip():
            flush()
            continue
        heading = HEADING.match(line) or HTML_HEADING.match(line)
        if heading:
            flush()
            mark = heading.group(1)
            # One level down: the suggest page's own headings come first.
            tag = f"h{min(6, (len(mark) if mark.startswith('#') else int(mark)) + 1)}"
            out.append(f"<{tag}>{inline(heading.group(2))}</{tag}>")
            continue
        if SHARED.match(line):
            flush()
            what = "A power from another passage" if "power:" in line else "Text shared from another passage"
            out.append(f'<p class="shared">({what} is printed here, as it is.)</p>')
            continue
        if para and ITEM.match(line) and not ITEM.match(para[0]) and (not ORDERED.match(line) or line[:2] in ("1.", "1)")):
            flush()  # a list item breaks a paragraph, as in the books
        para.append(line)
    flush()
    return "".join(out)
