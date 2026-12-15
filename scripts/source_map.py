"""Map every target of the rules index to the sources its words come from (#559).

Run by scripts/rules-index.sh after rules_index.py; see
docs/architecture/source_map.md. Standard library only: the data files come
in as JSON Lines that yq made from the YAML ({"file": …, "data": …}).

A target's words come from a data file's string fields, or from a Markdown
text file (the part before its first heading, or one of its sections), or
from neither: "layout", the words of a chapter's .typ. A part is mapped to the
deepest target whose printed text contains its words, so a mapping is only
ever made where the book prints the part, which is the check.
"""

import argparse
import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

# Data-file keys that aren't wording a suggestion may change: an entry's
# title (renaming an entry isn't a suggestion), its target id, index term,
# the church a guild follows, and paths.
NOT_WORDING = {"title", "id", "index", "faith", "power", "powers", "image"}
INCLUDE = re.compile(r"<!-- include: (/books/\S+?)(?:#([\w-]+))? -->")
COMMENT = re.compile(r"<!--.*?-->", re.S)
TAG = re.compile(r"<[^>]+>")
LINK = re.compile(r"\]\([^)]*\)")
WORD = re.compile(r"[^\W_]+")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")
HTML_HEADING = re.compile(r'^<h([1-6])(?: id="([^"]+)")?>(.*?)</h\1>\s*$')
PATH = re.compile(r"/books/[\w./-]+?\.(?:yaml|md)")
SHORT = 3  # parts with fewer words match too much to place by content alone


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


class Sources:
    def __init__(self, root, data_jsonl):
        self.root = root
        self.data = {}
        for line in open(data_jsonl, encoding="utf-8"):
            rec = json.loads(line)
            path = "/" + str(Path(rec["file"]).resolve().relative_to(root))
            self.data[path] = rec["data"]

    def read(self, path):
        return (self.root / path.lstrip("/")).read_text(encoding="utf-8")

    def expand(self, text, depth=0):
        """Text with include lines replaced by what they include, for matching."""

        def one(m):
            path, field = m.groups()
            if depth > 5:
                return ""
            if field:
                value = (self.data.get(path) or {}).get(field) or ""
                return self.expand(value, depth + 1)
            return self.expand(self.read(path), depth + 1)

        return INCLUDE.sub(one, text)


def leaves(data, prefix="", entry=None):
    """(field path, string, title of the nearest entry around it) for every
    string value that is wording."""
    if isinstance(data, dict):
        if prefix and isinstance(data.get("title"), str):
            entry = data.get("id") or slug(data["title"])
        for k, v in data.items():
            if k in NOT_WORDING or str(k).startswith("$"):
                continue
            yield from leaves(v, f"{prefix}.{k}" if prefix else str(k), entry)
    elif isinstance(data, list):
        for i, v in enumerate(data):
            yield from leaves(v, f"{prefix}[{i}]", entry)
    elif isinstance(data, str):
        if not PATH.fullmatch(data.strip()):
            yield prefix, data, entry


def sections(text):
    """A Markdown file's sections: (heading level, heading text, id, body),
    the first with level 0 for the text before any heading."""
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


class Book:
    def __init__(self, name, entries, root):
        self.name = name
        self.entries = {e["ref"]: e for e in entries}
        self.words = {r: words(e["text"]) for r, e in self.entries.items()}
        self.chapter_of = {r: e["chapter"] for r, e in self.entries.items()}
        self.order = {e["ref"]: i for i, e in enumerate(entries)}
        self._flat = {}
        self.root = root
        folder = root / "books" / name
        own = [p for p in folder.rglob("*") if p.suffix in (".yaml", ".md")
               and (p.relative_to(folder).parts[0] in ("data", "text"))
               and not p.name.startswith("_") and p.name != "README.md"]
        self.used = {"/" + str(p.relative_to(root)) for p in own}
        # Files of other books it names by path, and the chapters that name
        # each file (a hint for placing a part by content).
        self.chapters_naming = defaultdict(set)
        for typ in (folder / "chapters").rglob("*.typ"):
            text = typ.read_text(encoding="utf-8")
            title = chapter_title(typ, folder)
            for path in PATH.findall(text):
                self.used.add(path)
                if title:
                    self.chapters_naming[path].add(title)
            for rel in re.findall(r'"(\.\./(?:data|text)/[^"]+?\.(?:yaml|md))"', text):
                path = "/" + str((typ.parent / rel).resolve().relative_to(root))
                if title:
                    self.chapters_naming[path].add(title)
        for path in list(self.used):
            p = root / path.lstrip("/")
            if p.suffix in (".yaml", ".md") and p.exists():
                for other in PATH.findall(p.read_text(encoding="utf-8")):
                    self.used.add(other)

    def slug_refs(self, s):
        """The targets with a slug: `s`, then `s~2`, `s~3`… for repeats."""
        out, n = [], 1
        while True:
            ref = f"{self.name}:{s}" + (f"~{n}" if n > 1 else "")
            if ref not in self.entries:
                return out
            out.append(ref)
            n += 1

    def flat(self, ref):
        """The words of a target and of every target under it, in order."""
        if ref not in self._flat:
            self._flat[ref] = " ".join(
                [words(self.entries[ref]["title"]), self.words[ref]]
                + [self.flat(c) for c in self.entries[ref]["children"]])
        return self._flat[ref]

    def subtree(self, ref):
        out, todo = [], [ref]
        while todo:
            r = todo.pop()
            if r in self.entries:
                out.append(r)
                todo.extend(self.entries[r]["children"])
        return out

    def place(self, ps, candidates, after=-1):
        """The deepest candidate whose own text contains the words. When the
        same words are printed in several (a class's versions), the first at
        or after `after` in document order: a file's parts are printed in the
        file's order."""
        hits = [r for r in candidates if all(contains(self.flat(r), x) for x in ps)]
        if not hits:
            return None
        deepest = max(self.entries[r]["level"] for r in hits)
        hits = sorted((r for r in hits if self.entries[r]["level"] == deepest), key=self.order.get)
        if len(hits) == 1:
            return hits[0]
        later = [r for r in hits if self.order[r] >= after]
        return later[0] if later and after >= 0 else None

    def in_chapters(self, path):
        names = self.chapters_naming.get(path)
        refs = list(self.entries)
        return [r for r in refs if self.chapter_of[r] in names] if names else refs


def chapter_title(typ, folder):
    """The title of the chapter a .typ belongs to (its own `= ` heading, or
    the main file of a chapter split into parts)."""
    for candidate in (typ, folder / "chapters" / f"{typ.parent.name}.typ"):
        if candidate.exists():
            m = re.search(r"^=\s+(.+?)\s*(?:<[\w:-]+>)?$", candidate.read_text(encoding="utf-8"), re.M)
            if m:
                return m.group(1).strip()
    return None


def map_book(book, src, parts, unplaced, renameable):
    for path in sorted(book.used):
        if path.endswith(".yaml") and path in src.data:
            map_data(book, src, path, parts, unplaced)
        elif path.endswith(".md") and (src.root / path.lstrip("/")).exists():
            map_text(book, src, path, parts, unplaced, renameable)


def map_data(book, src, path, parts, unplaced):
    data = src.data[path]
    if not isinstance(data, dict):
        return
    fields = [(f, pieces(src.expand(v)), e) for f, v, e in leaves(data)]
    fields = [(f, w, e) for f, w, e in fields if w]
    if not fields:
        return
    # The entry the file is printed as: the target of its id or title (one of
    # several, when books print the title more than once), else the target
    # that prints all its words (a table), else the one that prints its
    # longest part.
    size = lambda ps: sum(len(x.split()) for x in ps)
    longest = max((w for _, w, _ in fields), key=size)
    anchor = fallback = None
    for key in ("id", "title"):
        if isinstance(data.get(key), str):
            refs = book.slug_refs(data[key] if key == "id" else slug(data[key]))
            fits = [r for r in refs if all(contains(book.flat(r), x) for x in longest)]
            # Of several, the one that prints most of the file's parts (the
            # three "3rd Backstab"s differ only in their stats).
            score = lambda r: sum(all(contains(book.flat(r), x) for x in w) for _, w, _ in fields)
            anchor = max(fits, key=score) if fits else None
            fallback = fallback or (refs[0] if refs else None)
            if anchor:
                break
    if anchor is None:
        seq = [words(data["title"])] if isinstance(data.get("title"), str) else []
        seq += [x for _, w, _ in fields for x in w]
        hits = [r for r in book.in_chapters(path) if all(contains(book.flat(r), x) for x in seq)]
        if hits:
            deepest = max(book.entries[r]["level"] for r in hits)
            hits = [r for r in hits if book.entries[r]["level"] == deepest]
            anchor = hits[0] if len(hits) == 1 else None
    if anchor is None and size(longest) >= SHORT:
        anchor = book.place(longest, book.in_chapters(path))
        inner = next(e for _, w, e in fields if w == longest)
        if anchor and inner and book.entries[anchor]["parent"]:
            anchor = book.entries[anchor]["parent"]
    anchor = anchor or fallback
    after = book.order[anchor] if anchor else -1
    for field, w, entry in fields:
        ref = None
        # Inside an entry of its own (a table's row, a class's version), that
        # entry's target, the first at or after the last part placed.
        subs = [r for r in book.slug_refs(entry) if book.order[r] >= after] if entry else []
        if subs:
            ref = book.place(w, book.subtree(subs[0]), after)
        if ref is None and anchor:
            ref = book.place(w, book.subtree(anchor), after)
        if ref is None and size(w) >= SHORT:
            ref = book.place(w, book.in_chapters(path), after)
        if ref:
            after = book.order[ref]
            parts[ref].append({"file": path.lstrip("/"), "field": field})
        elif anchor or size(w) >= SHORT:
            unplaced.append((book.name, path, field))


def map_text(book, src, path, parts, unplaced, renameable):
    after = -1
    for level, title, hid, body in sections(src.read(path)):
        w = pieces(src.expand(body))
        section = hid or (slug(TAG.sub("", title)) if title else None)
        ref = None
        if title is not None:
            # A heading's target: of the targets with its slug, the first at
            # or after the file's previous section that prints the body.
            refs = [r for r in book.slug_refs(section) if book.order[r] >= after]
            fits = [r for r in refs if all(contains(book.flat(r), x) for x in w)]
            ref = fits[0] if fits else None
            if ref:
                renameable.add(ref)
        elif w:
            ref = book.place(w, book.in_chapters(path))
        if ref:
            after = book.order[ref]
            parts[ref].append({"file": path.lstrip("/"), "section": section})
        elif w and (title is not None or sum(len(x.split()) for x in w) >= SHORT):
            unplaced.append((book.name, path, f"#{section}" if section else "(top)"))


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

    parts, unplaced, renameable = defaultdict(list), [], set()
    for name, entries in by_book.items():
        map_book(Book(name, entries, root), src, parts, unplaced, renameable)

    placed = {(p["file"], p.get("field") or p.get("section")) for ps in parts.values() for p in ps}
    unplaced = sorted({(b, p, f) for b, p, f in unplaced
                       if (p.lstrip("/"), f.lstrip("#") if f.startswith("#") else (None if f == "(top)" else f)) not in placed})
    printed_in = defaultdict(set)
    for ref, ps in parts.items():
        for p in ps:
            printed_in[p["file"]].add(ref.split(":")[0])
    out = {}
    for name, entries in by_book.items():
        for e in entries:
            ps = parts.get(e["ref"], [])
            files = sorted({p["file"] for p in ps})
            out[e["ref"]] = {
                "parts": ps,
                "layout": not ps and bool(e["text"].strip()),
                "renameable": e["ref"] in renameable,
                "books": sorted({b for f in files for b in printed_in[f]} | ({name} if ps else set())),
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

    layout = sum(1 for r in out.values() if r["layout"])
    editable = sum(1 for r in out.values() if r["parts"])
    print(f"source map: {editable} targets with sources, {layout} layout only "
          f"({100 * layout / max(1, editable + layout):.0f}% of those with text), "
          f"{len(unplaced)} source parts not placed", file=sys.stderr)
    # A part no book prints whole: a data file no chapter uses, or text the
    # build prints differently. Listed, not failed: a suggestion about it can
    # only be a report.
    for b, p, field in unplaced:
        print(f"  not placed: {b}: {p} {field}", file=sys.stderr)

if __name__ == "__main__":
    main()
