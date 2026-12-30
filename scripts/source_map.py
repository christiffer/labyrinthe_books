"""Map every target of the rules index to the sources its words come from (#559).

Run by scripts/rules-index.sh after rules_index.py; see
docs/architecture/source_map.md. Standard library only: the data files come
in as JSON Lines that yq made from the YAML ({"file": …, "data": …}).

A target's words come from a data file's fields, or from a Markdown text file
(the part before its first heading, or one of its sections), or from neither:
"layout", the words of a chapter's .typ. A data file is placed as a unit, on
the target it is printed as (its anchor), and its fields stay there unless a
target under the anchor is printed from that very field (a titled sub-entry
the file defines, a heading inside the field). Every mapping is checked: the
target, with the targets under it, must print the part's words.
"""

import argparse
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

# What a suggestion may change in a data file: its prose and its values. That
# is every string or number (prose, a stat's value, life, a cost, a range, a
# table cell) except under these keys:
FIXED = {
    # names: renaming an entry isn't a suggestion (#485), nor its target id
    # or index term
    "title", "name", "id", "index",
    # paths to other files
    "faith", "image",
    # fixed labels: a table's column headers, a guild section's label
    "columns", "label",
    # row keys: what a row is about, not what it says (a level table's level,
    # a status's rank or stage, a benefit's tier, the class a cost row is
    # for, a race's class options: class names and Yes/No flags such as
    # power_user)
    "level", "rank", "stage", "tier", "class", "class_options",
    # not printed: a post-8th ability's table, which its heading gives
    "T",
    # layout
    "widths",
}

INCLUDE = re.compile(r"<!-- include: (/books/\S+?)(?:#([\w-]+))? -->")
# What a suggestion must keep as it is: a comment that prints another file
# (shared content, #161) or a power of its own.
KEEP = re.compile(r"<!-- (?:include|power): /books/\S+ -->")
TAG = re.compile(r"<[^>]+>")
LINK = re.compile(r"\]\([^)]*\)")
# Digits and letters are words of their own: a cost of 50 is printed "50pts".
WORD = re.compile(r"\d+|[^\W\d_]+")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")
HTML_HEADING = re.compile(r'^<h([1-6])(?: id="([^"]+)")?>(.*?)</h\1>\s*$')
PATH = re.compile(r"/books/[\w./-]+?\.(?:yaml|md)")
FAITH = re.compile(r"^faith:[ \t]*(/books/\S+?\.md)[ \t]*$", re.M)
# A chapter's use of one field of another book's file: yaml("…").background,
# or prose-from("…", field: "background") (#555).
FIELD_USE = re.compile(r'"(/books/[\w./-]+?\.yaml)"(?:\)\.(\w+)|\s*,\s*field:\s*"(\w+)")')
# The sections of a Divine Guidance church that a guild of its faith prints
# (faith-sections in books/lib/components.typ).
FAITH_SECTIONS = ("prerequisites", "pre-requisites", "restrictions", "miracle list",
                  "denominational miracle", "ethos", "membership")
SHORT = 3   # fewer words: never placed by content alone
STRONG = 8  # an entry with no target of its own is placed by its longest
            # part only when that has at least this many words
WHOLE = None  # a book prints the whole file (else: a set of its fields, or FAITH_USE)
FAITH_USE = "faith"
# Evolution (Classes) prints the by-level tables of every class with an
# "at 8th level" section (#600), and the class's own book the rest of the file.
BY_LEVEL_USE = "by level"
AT_8TH_CLASSES = re.compile(r"at-8th-classes\(\((.*?)\)\)", re.S)
CLASS_FILE = re.compile(r"/books/([\w-]+)/data/(?:advanced_)?classes/")


def by_level(data, field):
    """Whether a field of a class file is printed with its by-level tables
    (by-level-entry in books/lib/components.typ), not on the class's page."""
    if not isinstance(data, dict) or "at_8th" not in data:
        return False
    m = re.match(r"tables\[(\d+)\]\.(?!after\b)", field)
    if m:
        return bool(data["tables"][int(m.group(1))].get("by_level"))
    return field.startswith("levels[")


# A book's life scale appendix prints its scales' 8th-level life (#600), and
# Evolution (Classes) the whole file (life-scales-at-8th, life-scales-by-level).
LIFE_SCALE = re.compile(r"/books/([\w-]+)/data/(?:\w+/)*life_scales/")


def other_level(book, path, data, field):
    """Whether a field of a life scale is its life at a level other than 8th,
    which the scale's own book doesn't print."""
    scale = LIFE_SCALE.match(path)
    cell = re.fullmatch(r"rows\[\d+\]\[(\d+)\]", field)
    if not scale or scale.group(1) != book or not cell:
        return False
    i = int(cell.group(1))
    return i > 0 and "8th" not in str(data["columns"][i])


def wording(key, value):
    """The one rule for what in a data file a suggestion may change: strings
    and numbers, not under a FIXED key; not a path, not a true/false flag."""
    if key is not None and (key in FIXED or str(key).startswith("$")):
        return False
    if isinstance(value, bool):
        return False
    if isinstance(value, (dict, list, int, float)):
        return True
    return isinstance(value, str) and not PATH.fullmatch(value.strip())


def slug(title):
    """As books/lib/refs.typ makes one: lower case, each run of characters
    other than letters and digits a hyphen."""
    return re.sub(r"[\W_]+", "-", title.lower()).strip("-")


def words(text):
    """The words of a source or printed text, for containment: links' targets
    and markup dropped, letters and digits only, lower case."""
    text = LINK.sub("]", text)
    text = TAG.sub(" ", text)
    return " ".join(w.lower() for w in WORD.findall(text))


def contains(haystack, needle):
    return f" {needle} " in f" {haystack} "


SPLIT = re.compile(r"^(?:#{1,6}[ \t].*|<h[1-6][^>]*>.*|<!-- power: \S+ -->)$", re.M)


def pieces(text):
    """A part's words, split where the book prints a target of its own inside
    it (a Markdown heading, a power line): each piece is printed whole."""
    return tuple(w for w in (words(x) for x in SPLIT.split(text)) if w)


def size(ps):
    return sum(len(x.split()) for x in ps)


def kept(text):
    """The lines of a part that a suggestion must keep, and whether the part
    is nothing but those (its words are then the included file's, whose own
    part carries them)."""
    keep = KEEP.findall(text)
    return keep, bool(keep) and not words(KEEP.sub("", text))


def sections(text):
    """A Markdown file's sections: (heading level, heading text, id, body),
    the first with level 0 for the text before any heading. A section runs
    to the next heading, whatever its level."""
    out = [[0, None, None, []]]
    fence = False
    for line in text.splitlines():
        if line.startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else HEADING.match(line)
        h = None if fence or m else HTML_HEADING.match(line)
        if m:
            out.append([len(m.group(1)), m.group(2), None, []])
        elif h:
            out.append([int(h.group(1)), h.group(3), h.group(2), []])
        else:
            out[-1][3].append(line)
    return [(lvl, title, hid, "\n".join(body)) for lvl, title, hid, body in out]


def section_keys(secs):
    """Each section's address: its heading's id or slug (None before the
    first heading), and its occurrence of that key in the file (1, 2, …)."""
    seen = Counter()
    out = []
    for _, title, hid, _ in secs:
        key = hid or (slug(TAG.sub("", title)) if title is not None else None)
        seen[key] += 1
        out.append((key, seen[key]))
    return out


def faith_printed(secs):
    """Which of a church's sections a guild of its faith prints, as
    faith-essentials does: the text under its title, then the `### `
    sections whose heading starts with one of FAITH_SECTIONS, each with the
    deeper headings in it."""
    out, state, titled = [], False, False
    for level, title, _, _ in secs:
        if title is None:
            out.append(False)
            continue
        if not titled:
            titled = state = True
        elif level == 3:
            state = TAG.sub("", title).strip().lower().startswith(FAITH_SECTIONS)
        out.append(state)
    return out


class Sources:
    def __init__(self, root, data_jsonl):
        self.root = root
        self.data = {}
        self.problems = set()
        for line in open(data_jsonl, encoding="utf-8"):
            rec = json.loads(line)
            path = "/" + str(Path(rec["file"]).resolve().relative_to(root))
            self.data[path] = rec["data"]

    def read(self, path):
        return (self.root / path.lstrip("/")).read_text(encoding="utf-8")

    def exists(self, path):
        return (self.root / path.lstrip("/")).is_file()

    def expand(self, text, depth=0):
        """Text with include lines replaced by what they include, for matching.
        An include of what isn't text (a field that isn't a string, a data
        file whole, a missing file) is reported and left out."""

        def one(m):
            path, field = m.groups()
            if depth > 5:
                self.problems.add(f"{path}: includes nested too deep")
                return ""
            if field:
                data = self.data.get(path)
                value = data.get(field) if isinstance(data, dict) else None
                if not isinstance(value, str):
                    self.problems.add(f"{path}#{field}: included, but not a text field")
                    return ""
                return self.expand(value, depth + 1)
            if not path.endswith(".md") or not self.exists(path):
                self.problems.add(f"{path}: included, but not a Markdown file")
                return ""
            return self.expand(self.read(path), depth + 1)

        return INCLUDE.sub(one, text) if isinstance(text, str) else ""


def entry_keys(entry):
    """The slugs an entry's target may have: its id, its index term (a
    post-8th ability's target), its title's."""
    if not isinstance(entry, dict):
        return ()
    keys = [entry.get("id"), entry.get("index"), entry.get("title")]
    keys = [k if i == 0 else slug(k) for i, k in enumerate(keys) if isinstance(k, str)]
    return tuple(dict.fromkeys(keys))


def leaves(data, prefix="", chain=(), top=True):
    """(field path, value as text, sub-entries around it) for every value a
    suggestion may change. A sub-entry is a titled item inside the file (a
    class's version, a section's power), by its id or title's slug."""
    if isinstance(data, dict):
        if not top and isinstance(data.get("title"), str):
            chain += (entry_keys(data),)
        for k, v in data.items():
            if wording(k, v):
                yield from leaves(v, f"{prefix}.{k}" if prefix else str(k), chain, False)
    elif isinstance(data, list):
        for i, v in enumerate(data):
            if wording(None, v):
                yield from leaves(v, f"{prefix}[{i}]", chain, False)
    elif isinstance(data, str):
        yield prefix, data, chain
    elif isinstance(data, (int, float)) and not isinstance(data, bool):
        yield prefix, str(data), chain


class Book:
    def __init__(self, name, entries, root, src):
        self.name = name
        self.entries = {e["ref"]: e for e in entries}
        self.words = {r: words(e["text"]) for r, e in self.entries.items()}
        self.chapter_of = {r: e["chapter"] for r, e in self.entries.items()}
        self.order = {e["ref"]: i for i, e in enumerate(entries)}
        self._flat, self._subtree = {}, {}
        # Every slug a target answers to, its own and its aliases (a target
        # with an id keeps its title's slug as an alias, so `s~2` may follow
        # an alias `s`).
        self.by_slug = defaultdict(set)
        for e in entries:
            for r in [e["ref"]] + e.get("aliases", []):
                self.by_slug[re.sub(r"~\d+$", "", r.split(":", 1)[1])].add(e["ref"])
        folder = root / "books" / name
        own = [p for p in folder.rglob("*") if p.suffix in (".yaml", ".md")
               and (p.relative_to(folder).parts[0] in ("data", "text"))
               and not p.name.startswith("_") and p.name != "README.md"]
        # What the book prints of each file: WHOLE, a set of its fields,
        # FAITH_USE (a church's essentials) or BY_LEVEL_USE.
        self.uses = {}
        for p in own:
            self.use("/" + str(p.relative_to(root)), WHOLE)
        # Files of other books it names by path, and the chapters that name
        # each file (a hint for placing a part by content).
        self.chapters_naming = defaultdict(set)
        for typ in sorted((folder / "chapters").rglob("*.typ")):
            text = typ.read_text(encoding="utf-8")
            title = chapter_title(typ, folder)
            fields = defaultdict(set)
            for path, field, keyword in FIELD_USE.findall(text):
                fields[path].add(field or keyword)
            for path in PATH.findall(text):
                bare = re.search(re.escape(f'"{path}"') + r"(?!\)\.\w|\s*,\s*field:)", text)
                self.use(path, WHOLE if bare or path not in fields else fields[path])
                if title:
                    self.chapters_naming[path].add(title)
            for listed in AT_8TH_CLASSES.findall(text):
                for path, data in src.data.items():
                    file = CLASS_FILE.match(path)
                    if file and f'"{file.group(1)}"' in listed and isinstance(data, dict) and "at_8th" in data:
                        self.use(path, BY_LEVEL_USE)
                        if title:
                            self.chapters_naming[path].add(title)
            for rel in re.findall(r'"(\.\./(?:data|text)/[^"]+?\.(?:yaml|md))"', text):
                path = "/" + str((typ.parent / rel).resolve().relative_to(root))
                if title:
                    self.chapters_naming[path].add(title)
        # And what the files it prints name in turn, until nothing new.
        done = {}
        while True:
            todo = [(p, u) for p, u in self.uses.items() if done.get(p, "?") != u]
            if not todo:
                break
            for path, use in todo:
                done[path] = set(use) if isinstance(use, set) else use
                for other, spec in named(src, path, use):
                    self.use(other, spec)

    def use(self, path, spec):
        old = self.uses.get(path, "absent")
        if old == "absent":
            self.uses[path] = set(spec) if isinstance(spec, set) else spec
        elif old is WHOLE or spec is WHOLE:
            self.uses[path] = WHOLE
        elif isinstance(old, set) and isinstance(spec, set):
            self.uses[path] = old | spec
        elif old != spec:  # a faith and some fields: it prints both
            self.uses[path] = WHOLE

    def slug_refs(self, s):
        """The targets with a slug (`s`, `s~2`… or an alias), in document order."""
        return sorted(self.by_slug.get(s, ()), key=self.order.get)

    def flat(self, ref):
        """The words of a target and of every target under it, in order."""
        if ref not in self._flat:
            self._flat[ref] = " ".join(
                [words(self.entries[ref]["title"]), self.words[ref]]
                + [self.flat(c) for c in self.entries[ref]["children"]])
        return self._flat[ref]

    def cells(self, ref):
        """The words of a target's own text, cell by cell: split at table
        rules, stat separators, bold and line breaks."""
        return {words(x) for x in re.split(r"[;:|\n]|\*\*", self.entries[ref]["text"])}

    def prints(self, ref, ps):
        return all(contains(self.flat(ref), x) for x in ps)

    def subtree(self, ref):
        if ref not in self._subtree:
            out, todo = set(), [ref]
            while todo:
                r = todo.pop()
                if r in self.entries:
                    out.add(r)
                    todo.extend(self.entries[r]["children"])
            self._subtree[ref] = out
        return self._subtree[ref]

    def headings_under(self, ref):
        """The plain headings under an entry, not inside another entry under
        it: those its component prints."""
        out, todo = [], list(self.entries[ref]["children"])
        while todo:
            r = todo.pop(0)
            if r in self.entries and self.entries[r]["kind"] == "heading":
                out.append(r)
                todo.extend(self.entries[r]["children"])
        return out

    def deepest(self, ps, candidates, in_order=False):
        """The one deepest candidate that prints the words, or None (none, or
        several equally deep). With `in_order`, of several equally deep, the
        one that prints most of the parts next to each other, in order (a
        table's cells, row by row), if only one does."""
        hits = [r for r in candidates if self.prints(r, ps)]
        if not hits:
            return None
        level = max(self.entries[r]["level"] for r in hits)
        hits = [r for r in hits if self.entries[r]["level"] == level]
        if len(hits) > 1 and in_order:
            pairs = [f"{a} {b}" for a, b in zip(ps, ps[1:])]
            score = {r: sum(contains(self.flat(r), x) for x in pairs) for r in hits}
            best = max(score.values())
            hits = [r for r in hits if score[r] == best] if best else hits
        return hits[0] if len(hits) == 1 else None

    def in_chapters(self, path):
        names = self.chapters_naming.get(path)
        refs = list(self.entries)
        return [r for r in refs if self.chapter_of[r] in names] if names else refs


def named(src, path, use):
    """The files a file names in what a book prints of it, with what of each
    it prints: an include line's field, a guild's faith, else the whole."""
    if use is FAITH_USE:
        if not src.exists(path):
            return []
        secs = sections(src.read(path))
        text = "\n".join(s[3] for s, p in zip(secs, faith_printed(secs)) if p)
    elif use is BY_LEVEL_USE:
        text = "\n".join(str(t.get("note", "")) for t in src.data[path].get("tables", []) if t.get("by_level"))
    elif isinstance(use, set):
        data = src.data.get(path)
        text = "\n".join(str(data.get(f, "")) for f in sorted(use)) if isinstance(data, dict) else ""
    elif src.exists(path):
        text = src.read(path)
    else:
        return []
    out = [(p, {f} if f else WHOLE) for p, f in INCLUDE.findall(text)]
    out += [(p, FAITH_USE) for p in FAITH.findall(text)]
    special = {p for p, _ in out}
    out += [(p, WHOLE) for p in PATH.findall(text) if p not in special and p != path]
    return out


def chapter_title(typ, folder):
    """The title of the chapter a .typ belongs to (its own `= ` heading, or
    the main file of a chapter split into parts)."""
    for candidate in (typ, folder / "chapters" / f"{typ.parent.name}.typ"):
        if candidate.exists():
            m = re.search(r"^=\s+(.+?)\s*(?:<[\w:-]+>)?$", candidate.read_text(encoding="utf-8"), re.M)
            if m:
                return m.group(1).strip()
    return None


def part_key(p):
    return (p["file"], p.get("field"), p.get("section"), p.get("n", 1))


class Map:
    """What the run finds: each target's parts, the parts each book prints,
    and the books each part was placed in."""

    def __init__(self):
        self.parts = defaultdict(list)
        self.expected = defaultdict(dict)  # book -> {part key: label}
        self.placed = defaultdict(set)     # part key -> books
        self.renameable = set()

    def expect(self, book, part, label):
        self.expected[book.name][part_key(part)] = label

    def add(self, book, ref, part):
        key = part_key(part)
        if all(part_key(p) != key for p in self.parts[ref]):
            self.parts[ref].append(part)
        self.placed[key].add(book.name)


def map_book(book, src, m):
    anchors = {}
    for path, use in sorted(book.uses.items(), key=lambda x: x[0]):
        if path.endswith(".yaml") and path in src.data:
            anchors[path] = map_data(book, src, path, use, m)
        elif path.endswith(".md") and use is not FAITH_USE and src.exists(path):
            map_text(book, src, path, m)
    # A guild of a faith prints the church's essentials (guild-entry): their
    # parts are the guild's.
    for path, anchor in sorted(anchors.items()):
        data = src.data[path]
        faith = data.get("faith") if isinstance(data, dict) else None
        if isinstance(faith, str) and src.exists(faith):
            map_faith(book, src, faith, anchor, m)


def units(data):
    """A data file's entries: the file, or each titled item of a file that is
    a list (a post-8th table's abilities); a list of untitled items (a level
    table) is one entry."""
    if isinstance(data, list) and any(isinstance(x, dict) and isinstance(x.get("title"), str) for x in data):
        return [(f"[{i}]", x) for i, x in enumerate(data) if isinstance(x, dict)]
    return [("", data)]


def map_data(book, src, path, use, m):
    """Place a data file's fields; returns its (first) entry's anchor."""
    data = src.data[path]
    if not isinstance(data, (dict, list)):
        src.problems.add(f"{path}: neither a mapping nor a list")
        return None
    file = path.lstrip("/")
    first, after = None, -1
    for prefix, unit in units(data):
        fields = []
        for field, value, chain in leaves(unit, prefix):
            top = re.match(r"\.?([^.\[]+)", field[len(prefix):])
            if isinstance(use, set) and (not top or top.group(1) not in use):
                continue
            if by_level(data, field) != (use is BY_LEVEL_USE):
                continue
            if other_level(book.name, path, data, field):
                continue
            keep, only = kept(value)
            if only:
                continue  # the included file's part carries these words
            w = pieces(src.expand(value))
            if w:
                fields.append((field, w, chain, keep, value))
        title = unit.get("title") if isinstance(unit, dict) else None
        if use is BY_LEVEL_USE:
            title += " by Level"  # by-level-title in components.typ
            unit = {"title": title}
        anchor = find_anchor(book, path, unit, title, fields, after)
        if anchor:
            after = book.order[anchor]
            first = first or anchor
        last = after
        for field, w, chain, keep, value in fields:
            part = {"file": file, "field": field}
            if keep:
                part["keep"] = keep
            m.expect(book, part, field)
            ref = None
            if anchor:
                # A titled sub-entry printed as a target of its own under the
                # anchor (a version, a power): that target, the first at or
                # after the last one placed.
                below = book.subtree(anchor)
                for e in reversed(chain):
                    ref = next((r for k in e for r in book.slug_refs(k) if r in below
                                and book.order[r] >= last and book.prints(r, w)), None)
                    if ref:
                        break
                # A heading the entry's component prints the field under
                # ("Post 8th Level Development"): the one such heading
                # whose own text prints it. Never for short parts.
                if ref is None and size(w) >= SHORT:
                    hits = [r for r in book.headings_under(anchor)
                            if all(contains(book.words[r], x) for x in w)]
                    ref = hits[0] if len(hits) == 1 else None
                if ref is None and book.prints(anchor, w):
                    ref = anchor
            if ref is None:
                continue
            last = max(last, book.order[ref])
            m.add(book, ref, part)
            # Headings inside the field print as targets under it: they are
            # the field's too.
            at = book.order[ref]
            for _, head, hid, _ in sections(value)[1:]:
                hs = hid or slug(TAG.sub("", head))
                hit = next((r for r in book.slug_refs(hs) if r in book.subtree(ref)
                            and book.order[r] > at), None)
                if hit:
                    at = book.order[hit]
                    m.add(book, hit, dict(part))
                    if book.entries[hit]["kind"] == "heading":
                        m.renameable.add(hit)
    return first


def find_anchor(book, path, unit, title, fields, after):
    """The target an entry is printed as: of the targets of its id or title,
    the one that prints all its parts (or half of them and its longest),
    the first at or after `after` of equals; else the one deepest target
    that prints the whole entry (a table); else, for an entry with a long
    part, the deepest that prints that part; else its title's target."""
    longest = max((w for _, w, _, _, _ in fields), key=size, default=())
    titled = None
    for key in entry_keys(unit):
        refs = book.slug_refs(key)
        titled = titled or (refs[0] if refs else None)
        if not refs:
            continue
        if not fields:
            later = [r for r in refs if book.order[r] >= after]
            return (later or refs)[0]
        score = {r: sum(book.prints(r, w) for _, w, _, _, _ in fields) for r in refs}
        good = [r for r in refs if score[r] == len(fields)
                or (2 * score[r] >= len(fields) and book.prints(r, longest))]
        if good:
            best = max(score[r] for r in good)
            good = [r for r in good if score[r] == best]
            # Of a target and one under it with the same name (a heading
            # and its table), the one under it.
            good = [r for r in good if not any(o != r and o in book.subtree(r) for o in good)]
            if len(good) > 1:
                # Two entries alike but for a stat ("Warrior Subclass", "1st
                # Class Warrior Subclass"): the one that prints most of the
                # parts as whole cells.
                exact = {r: sum(" ".join(w) in book.cells(r) for _, w, _, _, _ in fields) for r in good}
                good = [r for r in good if exact[r] == max(exact.values())]
            later = [r for r in good if book.order[r] >= after]
            return (later or good)[0]
    if not fields:
        return titled
    seq = ([words(title)] if title else []) + [x for _, w, _, _, _ in fields for x in w]
    if size(seq) >= SHORT:
        hit = book.deepest(seq, book.in_chapters(path), in_order=True)
        if hit:
            return hit
    if size(longest) >= STRONG:
        hit = book.deepest(longest, book.in_chapters(path))
        inner = next(c for _, w, c, _, _ in fields if w == longest)
        if hit and inner and book.entries[hit]["parent"]:
            hit = book.entries[hit]["parent"]
        if hit:
            return hit
    return titled


def text_part(src, file, key, n, body):
    """A section's part, whether it is only lines to keep, and its words."""
    keep, only = kept(body)
    part = {"file": file, "section": key}
    if n > 1:
        part["n"] = n
    if keep:
        part["keep"] = keep
    return part, only, pieces(src.expand(body))


def label(key, n):
    return (f"#{key}" + (f" ({n})" if n > 1 else "")) if key else "(top)"


def map_text(book, src, path, m):
    after = -1
    file = path.lstrip("/")
    secs = sections(src.read(path))
    for (level, title, hid, body), (key, n) in zip(secs, section_keys(secs)):
        part, only, w = text_part(src, file, key, n, body)
        if title is None and (only or not w):
            continue  # nothing, or only what other files carry
        m.expect(book, part, label(key, n))
        ref = None
        if title is not None:
            # A heading's target: of the targets with its slug, the first at
            # or after the file's previous section that prints the body.
            refs = [r for r in book.slug_refs(key) if book.order[r] >= after]
            ref = next((r for r in refs if book.prints(r, w)), None)
            if ref and book.entries[ref]["kind"] == "heading":
                m.renameable.add(ref)
        elif size(w) >= SHORT:
            ref = book.deepest(w, book.in_chapters(path))
        if ref:
            after = book.order[ref]
            m.add(book, ref, part)


def map_faith(book, src, path, anchor, m):
    """A church's essentials, as a guild of its faith prints them: on the
    guild's target, or a heading inside a section on its own target under
    the guild."""
    file = path.lstrip("/")
    secs = sections(src.read(path))
    for (level, title, hid, body), (key, n), printed in zip(secs, section_keys(secs), faith_printed(secs)):
        if not printed:
            continue
        part, only, w = text_part(src, file, key, n, body)
        if only or not w:
            continue
        m.expect(book, part, label(key, n) + " (faith essentials)")
        if not anchor:
            continue
        ref = anchor
        if level > 3:
            ref = next((r for r in book.slug_refs(key) if r in book.subtree(anchor)), anchor)
        if book.prints(ref, w):
            m.add(book, ref, part)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--index", type=Path, required=True)
    ap.add_argument("--data", type=Path, required=True)
    args = ap.parse_args()
    root = args.root.resolve()

    by_book = defaultdict(list)
    for line in open(args.index / "entries.jsonl", encoding="utf-8"):
        e = json.loads(line)
        by_book[e["book"]].append(e)
    src = Sources(root, args.data)

    m = Map()
    for name in sorted(by_book):
        map_book(Book(name, by_book[name], root, src), src, m)

    out = {}
    for name, entries in by_book.items():
        for e in entries:
            ps = m.parts.get(e["ref"], [])
            out[e["ref"]] = {
                "parts": ps,
                "layout": not ps and bool(e["text"].strip()),
                "renameable": e["ref"] in m.renameable,
                # Every book that prints one of its parts.
                "books": sorted({b for p in ps for b in m.placed[part_key(p)]}),
            }
    with open(args.index / "sources.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=None, separators=(",", ":"))

    # The sources themselves, as the chat server applies suggestions to them.
    dest = args.index / "sources"
    for p in list(root.glob("books/*/data/**/*.yaml")) + list(root.glob("books/*/text/**/*.md")) + \
            list(root.glob("books/lib/schemas/*.json")) + [root / "GLOSSARY.md"]:
        if p.name.startswith("_") and p.suffix == ".yaml":
            continue
        target = dest / p.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)

    # A part a book prints that isn't placed in it: text the build prints
    # differently, or words too short to place by content. Listed by book,
    # not failed: a suggestion about it can only be a report.
    unplaced = sorted((b, k[0], lbl) for b, exp in m.expected.items()
                      for k, lbl in exp.items() if b not in m.placed[k])
    layout = sum(1 for r in out.values() if r["layout"])
    editable = sum(1 for r in out.values() if r["parts"])
    print(f"source map: {editable} targets with sources, {layout} layout only "
          f"({100 * layout / max(1, editable + layout):.0f}% of those with text), "
          f"{len(unplaced)} source parts not placed", file=sys.stderr)
    for b, p, lbl in unplaced:
        print(f"  not placed: {b}: {p} {lbl}", file=sys.stderr)
    for problem in sorted(src.problems):
        print(f"  warning: {problem}", file=sys.stderr)


if __name__ == "__main__":
    main()
