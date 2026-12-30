#!/usr/bin/env python3
"""Mark what changed in the books since a base version, for the changes PDF.

    changes.py OLD_BOOKS NEW_BOOKS OUT_BOOKS

Copies NEW_BOOKS (a books/ folder) to OUT_BOOKS, then rewrites every source
file that differs from OLD_BOOKS with its changes marked word by word:

  data/**/*.yaml   every string and number in the data (written back as JSON,
                   which Typst's yaml() reads); removed entries, rows and files
                   are kept, marked as deleted. A root-relative path
                   ("/books/...", shared content or an image) is never
                   marked; one added or removed in a list is replaced by its
                   file's data, marked. A renamed file is compared with the
                   one it was, if most of its words are the same
  text/*.md        Markdown prose. An include line (<!-- include: … -->, here
                   or in a data string) added or removed is replaced by the
                   text it includes, marked (only where it differs, if it
                   replaces a copy of the text). Text moved to a new file, or
                   a file split up, is compared with where it was
  chapters/*.typ   the prose lines of chapters (code lines are left alone)

A deletion is wrapped in U+E001 … U+E002 and an insertion in U+E003 … U+E004.
These private-use characters never appear in the sources; books/lib/changes.typ
turns them into blue, struck-through or plain, text. A marked run is always
plain text within one line: Markdown or Typst markup next to a change stays
outside the markers (an insertion keeps its formatting, a deletion drops it),
so the marked sources still parse as they did.

Uses only the standard library, plus yq (in devbox) to read YAML.
"""

import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

DEL = ("\ue001", "\ue002")
INS = ("\ue003", "\ue004")
# An empty insertion: "something changed here" where the change can't be
# marked safely (it touches Typst code or markup). Still gets a change bar.
CHANGED = INS[0] + INS[1]

# `_` is markup, not part of a word. A Markdown link's destination, "](#target)"
# (a reference, books/lib/refs.typ) or "](url)", is one token, and markup.
# An include line (shared content, books/lib/markdown.typ) is one token too.
INCLUDE = re.compile(r"<!-- include: (/books/\S+?)(?:#([\w-]+))? -->")
# Any other comment (<!-- power: … -->) is markup.
# So are a reference in a chapter (#xref("…")), a label or tag (<…>), and a
# stretch of Typst code, which diff_chapter puts a number in place of.
CODE = re.compile("\uf000(\\d+)\uf001")
TOKEN = re.compile(r"<!-- .*? -->|\uf000\d+\uf001|#xref\(\"[^\"]*\"\)(?=\[)|</?[a-zA-Z][\w-]*>|\\.|\]\([^()\s]*\)|[^\W_]+|\s+|.", re.S)

# Characters that are markup, not text, when not escaped. A marked run never
# contains them: they stay outside the markers (insertions) or are dropped
# (deletions).
MARKUP = {
    "md": set("*_`[]<>|~"),
    "typ": set("*_`[]<>$#@"),
}
# Markup that starts a line: list items, headings, quotes.
LINE_START = {
    "md": re.compile(r"[ \t]*(?:[-+*]|\d+[.)]|#{1,6}|>)[ \t]+"),
    "typ": re.compile(r"[ \t]*(?:[-+/]|=+)[ \t]+"),
}
# In Typst, these make a run unsafe to mark at all (code, labels, maths).
TYP_UNSAFE = set("#$@<>")


def tokens(s):
    return TOKEN.findall(s)


def is_markup(tok, kind):
    if tok.startswith("\\"):
        # An escaped character is text; a backslash at a line end (or before
        # a space, in Typst) is a line break. Lines are marked one at a time,
        # so a line-end backslash arrives on its own.
        return tok == "\\" or tok[1:].isspace()
    return tok in MARKUP[kind] or tok.startswith(("](", "<!-- ", "#xref(", "\uf000")) or (len(tok) > 2 and tok[0] == "<")


# Only the marker of a heading: its level changed, which isn't a rules change.
HEADING_LEVEL = {"md": re.compile(r"#+"), "typ": re.compile(r"=+")}


def wrap_line(text, op, kind):
    """Mark one line's worth of changed text (no newlines in it)."""
    if not text:
        return ""
    if HEADING_LEVEL[kind].fullmatch(text.strip()):
        return text if op == "+" else ""
    if op == "-" and text.isspace():
        return ""  # deleted whitespace: nothing to show
    if op == "+" and text.isspace():
        return text
    o, c = DEL if op == "-" else INS
    out, run = [], []

    def flush():
        if run:
            s = "".join(run)
            core = s.strip()
            if not core:
                out.append(s)
            else:
                # Surrounding spaces stay outside, so they aren't struck out.
                i = s.index(core)
                out.append(s[:i] + o + core + c + s[i + len(core) :])
            run.clear()

    for tok in tokens(text):
        if is_markup(tok, kind):
            flush()
            if op == "+":
                out.append(tok)  # insertions keep their formatting
        else:
            run.append(tok)
    flush()
    return "".join(out)


def expand_includes(text, op):
    """An include line added or removed: the text it includes, from the new or
    the old tree, so that it shows as inserted or deleted. (A marked include
    line would no longer name its file.)"""
    def text_of(m):
        src = ROOTS[op] / Path(m.group(1)).relative_to("/books")
        if not src.is_file():
            return m.group(0)
        if m.group(2) is None:
            return src.read_text(encoding="utf-8").rstrip()
        return str((load_yaml(src) or {}).get(m.group(2), ""))
    return INCLUDE.sub(text_of, text)


def expand_moved(old, new):
    """Shared content (#161) that took the place of a copy of its text, or the
    other way round: when only one side has an include line, the text it
    includes, so that only the words that differ are marked."""
    a = {m.group(0) for m in INCLUDE.finditer(old)}
    b = {m.group(0) for m in INCLUDE.finditer(new)}

    def expand(text, op, others):
        return INCLUDE.sub(lambda m: m.group(0) if m.group(0) in others else expand_includes(m.group(0), op), text)

    return (expand(old, "-", b), expand(new, "+", a)) if a != b else (old, new)


def wrap(text, op, kind, at_line_start, joins=False):
    """Mark changed text that may span lines; newlines stay unmarked. `joins`:
    the last line is a deletion that runs into text that stays, so its list or
    heading marker goes, or it would turn that text into a list or heading."""
    if kind == "md":
        text = expand_includes(text, op)
    out = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if i > 0:
            out.append("\n")
        if i > 0 or at_line_start:
            m = LINE_START[kind].match(line)
            if m:
                if not (joins and i == len(lines) - 1):
                    out.append(m.group(0))  # keep list and heading markers
                line = line[m.end() :]
        out.append(wrap_line(line, op, kind))
    return "".join(out)


def opcodes(a, b):
    """Token-level diff of a and b, as (op, a_text, b_text) groups, op one of
    '=' and '~' (a change: a_text deleted, b_text inserted). Short equal
    stretches between two changes (a space, a one-letter word) join the change,
    so a rewritten phrase reads as one deletion and one insertion."""
    ta, tb = tokens(a), tokens(b)
    sm = SequenceMatcher(None, ta, tb, autojunk=False)
    groups = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        x, y = "".join(ta[i1:i2]), "".join(tb[j1:j2])
        groups.append(["=" if tag == "equal" else "~", x, y])
    slide_to_boundaries(groups)
    merged = []
    for k, g in enumerate(groups):
        between = 0 < k < len(groups) - 1
        if (
            g[0] == "="
            and between
            and len(g[1].strip()) <= 1
            and "\n" not in g[1]
            and merged
            and merged[-1][0] == "~"
        ):
            merged[-1][1] += g[1]
            merged[-1][2] += g[2]
        elif g[0] == "~" and merged and merged[-1][0] == "~":
            merged[-1][1] += g[1]
            merged[-1][2] += g[2]
        else:
            merged.append(g)
    return merged


def boundary_score(left, right):
    """How natural a place the boundary between left and right is for an edit
    to start or end (after diff-match-patch's semantic cleanup)."""
    if not left or not right:
        return 6
    if left.endswith("\n\n") or right.startswith("\n\n"):
        return 5
    if left.endswith("\n") or right.startswith("\n"):
        return 4
    if left[-1].isspace() or right[0].isspace():
        return 2
    if not left[-1].isalnum() or not right[0].isalnum():
        return 1
    return 0


def slide_to_boundaries(groups):
    """Slide each pure insertion or deletion between two equal stretches to the
    most natural place it could be (in place): an added paragraph takes its own
    full stop, not the previous paragraph's."""
    for k in range(1, len(groups) - 1):
        prev, g, nxt = groups[k - 1], groups[k], groups[k + 1]
        if g[0] != "~" or prev[0] != "=" or nxt[0] != "=" or (g[1] and g[2]):
            continue
        side = 1 if g[1] else 2
        before, edit, after = prev[1], g[side], nxt[1]
        # Slide as far left as possible, then try each position to the right.
        while before and edit and before[-1] == edit[-1]:
            before, edit, after = before[:-1], before[-1] + edit[:-1], edit[-1] + after
        best = (boundary_score(before, edit) + boundary_score(edit, after), before, edit, after)
        while after and edit and edit[0] == after[0]:
            before, edit, after = before + edit[0], edit[1:] + after[0], after[1:]
            score = boundary_score(before, edit) + boundary_score(edit, after)
            if score >= best[0]:
                best = (score, before, edit, after)
        _, before, edit, after = best
        prev[1] = prev[2] = before
        g[side] = edit
        nxt[1] = nxt[2] = after


def line_start(text, pos):
    return pos == 0 or text[pos - 1] == "\n"


def unsafe(text):
    """Whether Typst text has markup that can't be told from its words."""
    return any(ch in TYP_UNSAFE for tok in tokens(text) if not is_markup(tok, "typ") or len(tok) == 1 for ch in tok)


def diff_text(old, new, kind="md"):
    """`new` with the changes from `old` marked."""
    if kind == "md":
        old, new = expand_moved(old, new)
    out = []
    pa = pb = 0  # positions in old and new
    pending = False  # an unmarkable change on this line: flag it at the line end
    after_code = False  # out ends with Typst code: only a line break may follow
    for op, x, y in opcodes(old, new):
        if op == "=":
            if pending and "\n" in y:
                i = y.index("\n")
                y, pending = y[:i] + CHANGED + y[i:], False
            out.append(y)
        elif kind == "typ" and unsafe(x + y):
            # Markup that can't be wrapped (maths, inline code): show the new
            # text, with a change bar for its line.
            out.append(y)
            pending = True
        else:
            # A deletion that ends within a line that stays, and one that starts
            # within one too: its line breaks would split the line in two.
            joins = bool(x) and not x.endswith("\n") and new[pb + len(y) : pb + len(y) + 1] not in ("", "\n")
            if joins and "\n" in x and not line_start(new, pb):
                x_shown = " ".join(LINE_START[kind].sub("", line) for line in x.split("\n") if line.strip())
                d = wrap(x_shown, "-", kind, False)
            else:
                d = wrap(x, "-", kind, line_start(old, pa), joins)
            i = wrap(y, "+", kind, line_start(new, pb))
            # A space between a deletion and its replacement: "~~wirey~~ wiry".
            gap = " " if DEL[1] in d and INS[0] in i and not d[-1:].isspace() and not i[:1].isspace() else ""
            if DEL[1] in d:
                # Typst code keeps lines of its own, before and after.
                if after_code and not d.startswith("\n"):
                    d = "\n\n" + d
                if CODE.match(i or new[pb + len(y) :]):
                    gap = "\n\n"
            out.append(d + gap + i)
        if out[-1]:
            after_code = out[-1].endswith("\uf001")
        pa += len(x)
        pb += len(y)
    if pending:
        out.append(CHANGED)
    return "".join(out)


def diff_chapter(old, new):
    """A chapter's Typst source with the changes to its prose marked. Its code
    (typst_code_lines) is a framework matter: each stretch of it is one token
    in the diff, kept as it is in `new`, so the prose beside it is compared."""
    blocks = []

    def without_code(src):
        out, block = [], []

        def flush():
            if block:
                text = "\n".join(block)
                if text not in blocks:
                    blocks.append(text)
                out.append(f"\uf000{blocks.index(text)}\uf001")
                block.clear()

        for line, code in zip(src.split("\n"), typst_code_lines(src)):
            if code:
                block.append(line)
            else:
                flush()
                out.append(line)
        flush()
        return "\n".join(out)

    marked = diff_text(without_code(old), without_code(new), "typ")
    return CODE.sub(lambda m: blocks[int(m.group(1))], marked)


def typst_code_lines(src):
    """Per line, whether it's Typst code: a line starting with `#` or `//`,
    and the lines a code expression continues onto (open brackets)."""
    flags, depth = [], 0
    for line in src.split("\n"):
        s = line.lstrip()
        code = depth > 0 or s.startswith("#") or s.startswith("//")
        flags.append(code)
        if code:
            stripped = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
            stripped = re.sub(r"//.*", "", stripped)
            depth += sum(stripped.count(ch) for ch in "([{")
            depth -= sum(stripped.count(ch) for ch in ")]}")
            depth = max(depth, 0)
    return flags


# Layout settings, not rules text: never marked (a marked number is a string).
LAYOUT_KEYS = {"widths"}

# The old and new books/ folders, set by set_roots(): a root-relative path in the
# data ("/books/<book>/...") names a file in one of them.
ROOTS = {}


def set_roots(old_root, new_root):
    """Also run in each worker process, which has a ROOTS of its own."""
    ROOTS.update({"-": old_root, "+": new_root})


def is_path(value):
    """A root-relative file path (shared content, an image): never marked,
    since a marked path no longer names its file."""
    return isinstance(value, str) and value.startswith("/books/")


def inline_path(value, op):
    """A list item that is the path of a data file (a post-8th row, a guild's
    power) marked as inserted or deleted: the file's data, marked, which the
    components take in place of the path. Any other path stays as it is."""
    if value.endswith(".yaml"):
        src = ROOTS[op] / Path(value).relative_to("/books")
        if src.is_file():
            return mark_all(load_yaml(src), op)
    return value


def mark_all(value, op):
    """Mark every string and number in a value as inserted or deleted."""
    if isinstance(value, dict):
        return {k: v if k in LAYOUT_KEYS else mark_all(v, op) for k, v in value.items() if not (op == "-" and k in LAYOUT_KEYS)}
    if isinstance(value, list):
        return [inline_path(v, op) if is_path(v) else mark_all(v, op) for v in value]
    if isinstance(value, bool) or value is None or is_path(value):
        return value
    if isinstance(value, (int, float, str)):
        return wrap(str(value), op, "md", True)
    return value


def canon(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def similarity(a, b):
    """How alike two texts are, word by word (0 to 1)."""
    return SequenceMatcher(None, re.findall(r"\w+", a), re.findall(r"\w+", b), autojunk=False).ratio()


# What names an entry in a list, in order of preference.
NAME_KEYS = ("title", "label", "tier", "class", "level", "name")


def name_of(value):
    if isinstance(value, dict):
        return next((f"{k}: {value[k]}" for k in NAME_KEYS if k in value), None)
    return None


def pair_up(old, new):
    """The entries of two differing stretches of a list, paired: (old, new),
    with None for one that was added or removed. Entries that have a name pair
    up by it, then by their words; any others by their place."""
    if not old or not new or any(name_of(x) is None for x in old + new):
        # A path paired with something else is a removed item and an added one.
        n = min(len(old), len(new))
        pairs = []
        for a, b in zip(old, new):
            pairs += [(a, b)] if a == b or not (is_path(a) or is_path(b)) else [(a, None), (None, b)]
        return pairs + [(a, None) for a in old[n:]] + [(None, b) for b in new[n:]]
    pairs = []
    sm = SequenceMatcher(None, [name_of(x) for x in old], [name_of(x) for x in new], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            pairs += zip(old[i1:i2], new[j1:j2])
            continue
        left = list(old[i1:i2])
        for b in new[j1:j2]:
            k = next((k for k, a in enumerate(left) if similarity(canon(a), canon(b)) >= 0.5), None)
            if k is None:
                pairs.append((None, b))
            else:
                pairs += [(a, None) for a in left[:k]] + [(left[k], b)]
                del left[: k + 1]
        pairs += [(a, None) for a in left]
    return pairs


def diff_list(old, new):
    out = []
    sm = SequenceMatcher(None, [canon(x) for x in old], [canon(x) for x in new], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            out.extend(new[j1:j2])
            continue
        for a, b in pair_up(old[i1:i2], new[j1:j2]):
            if a is None:
                out.extend(mark_all([b], "+"))
            elif b is None:
                out.extend(mark_all([a], "-"))
            else:
                out.append(diff_value(a, b))
    return out


# The sections of a church's text that a guild prints: `faith-sections` in
# components.typ. One it doesn't print is removed, if the guild used to have it.
FAITH_SECTIONS = ("prerequisites", "restrictions", "miraclelist", "denominationalmiracle", "ethos", "membership")


def section_name(label):
    """A faith section's name, however it is spelt ("PRE-REQUISITES")."""
    return re.sub(r"[^a-z]", "", label.lower())


def diff_faith(old, new):
    """A guild that used to print its church's text itself and now prints
    Divine Guidance's (`faith`, guild-entry in components.typ): the old entry
    without the sections that text has too, and the text with its changes from
    them marked. The rest of the text is all new to the guild."""
    lines = (ROOTS["+"] / Path(new["faith"]).relative_to("/books")).read_text(encoding="utf-8").split("\n")
    old = dict(old)
    sections = list(old.get("sections", []))

    def body(name, text):
        for k, s in enumerate(sections):
            if section_name(s.get("label", "")) == name and set(s) <= {"label", "description"}:
                del sections[k]
                return True, diff_text(s.get("description", "").rstrip() + "\n", text)
        return False, wrap(text, "+", "md", True)

    parts = re.split(r"(?m)^### ", "\n".join(lines[1:]))
    out = [lines[0], "\n"]
    # The lines under the title: the guild's own officer lines, or new.
    officers = old.pop("officers", None) if "officers" not in new else None
    was = "\n\n".join(str(o) for o in officers or [])
    out.append(diff_text("\n" + was + "\n\n", parts[0]) if was else wrap(parts[0], "+", "md", True))
    for part in parts[1:]:
        head, _, text = part.partition("\n")
        if not section_name(head).startswith(FAITH_SECTIONS):
            continue
        kept, marked = body(section_name(head), text)
        out.append("### " + (head if kept else wrap_line(head, "+", "md")) + "\n" + marked)
    old["sections"] = sections
    return old, "".join(out)


def diff_value(old, new):
    if old == new and type(old) is type(new):
        return new
    if isinstance(old, dict) and isinstance(new, dict):
        if "faith" in new and "faith" not in old:
            old, text = diff_faith(old, new)
            return {**diff_value({**old, "faith": new["faith"]}, new), "faith-marked": text}
        out = {
            k: v if k in LAYOUT_KEYS else diff_value(old[k], v) if k in old else mark_all(v, "+")
            for k, v in new.items()
        }
        out.update({k: mark_all(v, "-") for k, v in old.items() if k not in new and k not in LAYOUT_KEYS})
        return out
    if isinstance(old, list) and isinstance(new, list):
        return diff_list(old, new)
    if is_path(old) or is_path(new):
        return new
    if isinstance(old, list) != isinstance(new, list) and not isinstance(old, dict) and not isinstance(new, dict):
        # A stat that became a list of them (one cost per class), or was one.
        as_list = [v if isinstance(v, list) else [] if v is None else [v] for v in (old, new)]
        if isinstance(new, list):
            marked = diff_list(as_list[0], new)
            return marked if len(marked) == len(new) else mark_all(new, "+")
        return diff_text(" / ".join(str(v) for v in as_list[0]), str(new)) if new is not None else None
    scalar = (int, float, str)
    if isinstance(old, scalar) and isinstance(new, scalar) and not isinstance(old, bool):
        return diff_text(str(old), str(new))
    return mark_all(new, "+")


def load_yaml(path):
    out = subprocess.run(["yq", "-o=json", ".", str(path)], check=True, capture_output=True, text=True)
    return json.loads(out.stdout) if out.stdout.strip() else None


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def is_data(rel):
    return rel.suffix == ".yaml" and "data" in rel.parts and not rel.name.startswith("_")


def text_sources(old_root, new_root, book):
    """The old text of each text file a book has gained, from the files it has
    lost: {new path: old text}. Each paragraph of a lost file goes with the new
    file that has it (or most of it), and one that none has with the paragraph
    before it, so that it shows as deleted there."""
    def files(root):
        return {p.relative_to(root): p.read_text(encoding="utf-8") for p in sorted((root / book).glob("text/**/*.md"))}

    old, new = files(old_root), files(new_root)
    lost = {rel: text for rel, text in old.items() if rel not in new}
    gained = {rel: text for rel, text in new.items() if rel not in old}
    if not lost or not gained:
        return {}

    def paragraphs(text):
        return [p for p in re.split(r"\n\s*\n", text) if p.strip()]

    def key(par):
        return tuple(re.findall(r"\w+", par.lower()))

    exact, by_word = {}, {}
    pars = [(rel, key(p)) for rel, text in gained.items() for p in paragraphs(text)]
    for n, (rel, k) in enumerate(pars):
        exact.setdefault(k, rel)
        for w in set(k):
            by_word.setdefault(w, set()).add(n)

    def home(k):
        if len(k) > 3 and k in exact:
            return exact[k]
        if len(k) < 8:
            return None  # too short to tell: goes with its neighbours
        # Only the paragraphs that share most words with it are worth a diff.
        shared = {}
        for w in set(k):
            for n in by_word.get(w, ()):
                shared[n] = shared.get(n, 0) + 1
        likely = sorted(shared, key=shared.get, reverse=True)[:5]
        score, rel = max(((SequenceMatcher(None, k, pars[n][1], autojunk=False).ratio(), pars[n][0]) for n in likely), default=(0, None))
        return rel if score >= 0.6 else None

    out = {}
    for text in lost.values():
        parts = paragraphs(text)
        homes = [home(key(p)) for p in parts]
        for i, p in enumerate(parts):
            if homes[i] is None:
                after = next((h for h in homes[i + 1 :] if h), None)
                before = homes[i - 1] if i else None
                # A heading goes with the text it heads.
                homes[i] = (after or before) if p.startswith("#") else (before or after)
            if homes[i]:
                out.setdefault(homes[i], []).append(p)
    return {rel: "\n\n".join(parts) + "\n" for rel, parts in out.items()}


def renamed_data(old_root, new_root, book):
    """The data files a book has renamed: {new path: old path}. A file that
    went from a folder is taken for the one new there most like it."""
    def files(root):
        return {p.relative_to(root) for p in (root / book).glob("data/**/*.yaml") if is_data(p.relative_to(root))}

    old, new = files(old_root), files(new_root)
    lost, out = sorted(old - new), {}
    for rel in sorted(new - old):
        text = (new_root / rel).read_text(encoding="utf-8")
        score, source = max(
            ((similarity((old_root / p).read_text(encoding="utf-8"), text), p) for p in lost if p.parent == rel.parent),
            default=(0, None),
        )
        if score >= 0.6:
            out[rel] = source
            lost.remove(source)
    return out


def mark_file(job):
    """Write a new or changed file with its changes marked."""
    kind, old_path, new_path, out_path, moved = job
    if kind == "data":
        new = load_yaml(new_path)
        write_json(out_path, diff_value(load_yaml(old_path), new) if old_path.is_file() else mark_all(new, "+"))
        return
    old = old_path.read_text(encoding="utf-8") if old_path.is_file() else moved
    new = new_path.read_text(encoding="utf-8")
    if kind == "typ":
        text = diff_chapter(old, new)
    else:
        text = diff_text(old, new, "md")
    out_path.write_text(text, encoding="utf-8")


def main(old_root, new_root, out_root):
    old_root, new_root, out_root = Path(old_root), Path(new_root), Path(out_root)
    set_roots(old_root, new_root)
    if out_root.exists():
        shutil.rmtree(out_root)
    shutil.copytree(new_root, out_root)
    counts = {"changed": 0, "added": 0, "removed": 0}
    books = [p.name for p in sorted(new_root.iterdir()) if p.is_dir() and (old_root / p.name).is_dir()]
    moved_text, renamed = {}, {}
    for book in books:
        moved_text.update(text_sources(old_root, new_root, book))
        renamed.update(renamed_data(old_root, new_root, book))

    jobs = []
    for new_path in sorted(new_root.rglob("*")):
        rel = new_path.relative_to(new_root)
        old_path = old_root / renamed.get(rel, rel)
        kind = (
            "data" if is_data(rel)
            else "md" if rel.suffix == ".md" and "text" in rel.parts
            else "typ" if rel.suffix == ".typ" and "chapters" in rel.parts
            else None
        )
        if kind is None or not new_path.is_file():
            continue
        if old_path.is_file() and old_path.read_bytes() == new_path.read_bytes():
            continue
        if not (old_root / rel.parts[0]).is_dir():
            continue  # a whole new book: nothing to compare it with
        counts["changed" if old_path.is_file() else "added"] += 1
        jobs.append((kind, old_path, new_path, out_root / rel, moved_text.get(rel, "")))
    # Each file on its own, on every processor.
    with ProcessPoolExecutor(initializer=set_roots, initargs=(old_root, new_root)) as pool:
        list(pool.map(mark_file, jobs, chunksize=4))

    # Data files removed since the base: put them back, marked as deleted, in
    # their old place in each folder's file list.
    for new_list in sorted(new_root.glob("*/data/_files.yaml")):
        rel = new_list.relative_to(new_root)
        old_list = old_root / rel
        if not old_list.is_file():
            continue
        book = rel.parts[0]
        old_files, new_files = load_yaml(old_list) or {}, load_yaml(new_list) or {}
        merged = {}
        for folder, paths in new_files.items():
            before = old_files.get(folder, [])
            out = []
            sm = SequenceMatcher(None, before, paths, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                out.extend(paths[j1:j2])
                for p in before[i1:i2]:
                    if p in paths or Path(p).relative_to("/books") in renamed.values():
                        continue
                    # Paths are root-relative: /books/<book>/data/...
                    src = old_root / Path(p).relative_to("/books")
                    if src.is_file() and Path(p).parts[2] == book:
                        write_json(out_root / Path(p).relative_to("/books"), mark_all(load_yaml(src), "-"))
                        out.append(p)
                        counts["removed"] += 1
            merged[folder] = out
        write_json(out_root / rel, merged)

    print(
        f"{counts['changed']} files changed, {counts['added']} added, "
        f"{counts['removed']} data files removed",
        file=sys.stderr,
    )


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
