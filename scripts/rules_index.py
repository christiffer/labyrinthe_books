"""Build the rules index (#504): every reference target of every book as an
entry the chat server reads, from the web site's HTML and `typst eval`.

    python3 -I scripts/rules_index.py --site build/site --queries <dir> \
        --out build/index --edition v26.12.1 --commit <sha> --site-url <url>

--site     a built site (scripts/site.sh). Each target is an empty
           <div id="<slug>" class="anchor"> just before its heading, or in the
           first cell of its row in a post-8th table (books/lib/refs.typ); the
           nth target of a slug is "<slug>~n", and an entry's own `id`, after
           its heading, has the class "anchor alias".
--queries  <book>.json per book: `typst eval` of each target's metadata and
           its page in the PDF, with the chapter markers (scripts/rules-index.sh),
           matched to the site's anchors by slug and n.
--books    the books in order (default: every <book>.json, sorted).

Writes to --out: manifest.json, books.json, entries.jsonl, refs_in.json and
glossary.md (from --glossary). See docs/architecture/rules_index.md.
"""

import argparse
import difflib
import hashlib
import html
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "input", "hr", "use", "path"}
SCHEMA_VERSION = 2


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, attrs, parent, []

    def get(self, name, default=None):
        return self.attrs.get(name, default)

    @property
    def classes(self):
        return (self.get("class") or "").split()

    def find(self, pred):
        for c in self.children:
            if isinstance(c, Node):
                if pred(c):
                    return c
                found = c.find(pred)
                if found:
                    return found
        return None

    def find_all(self, pred):
        for c in self.children:
            if isinstance(c, Node):
                if pred(c):
                    yield c
                yield from c.find_all(pred)


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root", {})

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, dict(attrs), self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(path):
    b = TreeBuilder()
    b.feed(path.read_text(encoding="utf-8"))
    return b.root


def is_anchor(n):
    return isinstance(n, Node) and n.tag == "div" and "anchor" in n.classes


# --- Markdown ---------------------------------------------------------------

# Elements that start a block of their own; anything else is inline.
BLOCK = {"p", "div", "section", "figure", "table", "ul", "ol", "li", "blockquote", "details", "nav"} | {f"h{i}" for i in range(1, 7)}
# Invisible characters Typst writes (a zero-width space after "pts*", …).
INVISIBLE = re.compile("[​‌‍⁠﻿]")
# Stands for the entry's own URL in a figure's link, until the entry's ref
# (and so its anchor) is known.
HERE = "\x00here\x00"


def is_block(n):
    return isinstance(n, Node) and n.tag in BLOCK and not is_anchor(n)


class Renderer:
    """Renders HTML as Markdown. Links within the site become absolute URLs,
    with Typst's "loc-n" ids replaced by the id of the target's anchor."""

    def __init__(self, page_url, loc_ids):
        self.page_url, self.loc_ids = page_url, loc_ids

    def href(self, h):
        if re.match(r"^[a-z]+:", h):
            return h
        path, _, frag = h.partition("#")
        url = (
            self.page_url.rsplit("/", 1)[0] + "/" + path if path else self.page_url
        )
        url = normalise(url)
        if frag:
            url += "#" + self.loc_ids.get((page_key(url), frag), frag)
        return url

    def picture(self, n):
        """A picture as a link (product chat rule 2): an image to its file, and
        one built into the page (a rune, a glyph, a map: an inline SVG or a
        data: URL) to its entry on the site."""
        alt = (n.get("alt") or n.get("aria-label") or "").strip()
        label = ("image" if n.tag == "img" else "figure") + (f": {alt}" if alt else "")
        src = n.get("src") if n.tag == "img" else None
        return f"[{label}]({self.href(src) if src and not src.startswith('data:') else HERE})"

    def text(self, s):
        return INVISIBLE.sub("", s).replace("*", r"\*")

    def inline(self, n):
        if isinstance(n, str):
            return re.sub(r"\s+", " ", self.text(n))
        if is_anchor(n) or n.get("data-pagefind-ignore") is not None:
            return ""
        t = n.tag
        if t in ("ul", "ol"):
            return "\n" + self.list(n) + "\n"
        if t == "table":
            return "\n\n" + self.table(n) + "\n\n"
        inner = "".join(self.inline(c) for c in n.children)
        if t == "br":
            return "\\\n"
        if t in ("strong", "b"):
            return wrap("**", inner)
        if t in ("em", "i"):
            return wrap("*", inner)
        if t == "a" and n.get("href"):
            return f"[{inner.strip()}]({self.href(n.get('href'))})" if inner.strip() else ""
        if t in ("svg", "img"):
            return self.picture(n)
        if t in BLOCK:
            # Block content inside a cell or a list item.
            return "\n\n" + inner.strip() + "\n\n"
        return inner

    def list(self, n):
        """A list, an item to a line ("- " or "1. "), nested lists indented."""
        items = [c for c in n.children if isinstance(c, Node) and c.tag == "li"]
        out = []
        for i, li in enumerate(items):
            mark = f"{i + 1}." if n.tag == "ol" else "-"
            body = clean("".join(self.inline(c) for c in li.children))
            body = re.sub(r"\n+", "\n", body).replace("\n", "\n  ")
            out.append(f"{mark} {body}")
        return "\n".join(out)

    def block(self, n):
        """Markdown for a block element (no anchors inside)."""
        if isinstance(n, str):
            return clean(self.inline(n))
        t = n.tag
        if is_anchor(n):
            return ""
        if re.fullmatch(r"h[1-6]", t):
            return "#" * int(t[1]) + " " + clean(self.inline(n))
        if t == "table":
            return self.table(n)
        if t in ("ul", "ol"):
            return self.list(n)
        if t == "blockquote":
            return "\n".join("> " + l for l in clean(self.blocks(n.children)).split("\n"))
        if t == "svg":
            return self.picture(n)
        if t in ("div", "section", "figure", "li"):
            return self.blocks(n.children)
        return clean(self.inline(n))

    def blocks(self, nodes):
        """Block elements apart, each run of inline content between them one
        paragraph."""
        out, run = [], []

        def flush():
            s = clean("".join(self.inline(x) for x in run))
            run.clear()
            if s:
                out.append(s)

        for c in nodes:
            if is_block(c):
                flush()
                b = self.block(c)
                if b.strip():
                    out.append(b)
            else:
                run.append(c)
        flush()
        return "\n\n".join(out)

    def cell(self, c, paragraphs=False):
        s = clean(self.inline(c))
        if paragraphs:
            return s
        # A pipe table's cell is one line: its lines and list items as <br>.
        s = s.replace("|", r"\|").replace("\\\n", "\n")
        return re.sub(r"\n+", "<br>", s)

    def table(self, n):
        grid = [cells(r) for r in rows(n)]
        spans = any(c.get("colspan") or c.get("rowspan") for r in grid for c in r)
        widths = {len(r) for r in grid}
        header = bool(grid) and bool(grid[0]) and all(c.tag == "th" for c in grid[0])
        if header and not spans and len(widths) == 1:
            head = [self.cell(c) for c in grid[0]]
            out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
            out += ["| " + " | ".join(self.cell(c) for c in r) + " |" for r in grid[1:]]
            return "\n".join(out)
        # A table with merged cells (a spell's stats) or no header row: a line
        # per row.
        return "\n".join(" · ".join(x for x in (self.cell(c, True) for c in r) if x) for r in grid)


def rows(table):
    """A table's own rows, not those of a table in one of its cells."""
    for c in table.children:
        if isinstance(c, Node) and c.tag == "tr":
            yield c
        elif isinstance(c, Node) and c.tag in ("thead", "tbody", "tfoot"):
            yield from (r for r in c.children if isinstance(r, Node) and r.tag == "tr")


def cells(row):
    return [c for c in row.children if isinstance(c, Node) and c.tag in ("td", "th")]


def unbold(s):
    return re.sub(r"^\*\*(.*)\*\*$", r"\1", s.strip())


def wrap(mark, s):
    if not s.strip():
        return s
    lead, core, trail = re.match(r"(\s*)(.*?)(\s*)$", s, re.S).groups()
    return f"{lead}{mark}{core}{mark}{trail}"


def clean(s):
    s = re.sub(r"[ \t]+\n", "\n", s)
    # A line break that ends a paragraph breaks nothing.
    s = re.sub(r"(?:\\\n[ \t]*)+(?=\n|$)", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def normalise(url):
    parts = []
    for p in url.split("/"):
        if p == "..":
            parts.pop()
        elif p != ".":
            parts.append(p)
    return "/".join(parts)


def page_key(url):
    """'<book>/<chapter>.html' from a site URL."""
    m = re.search(r"([^/]+/[^/#]+\.html)$", url.split("#")[0])
    return m.group(1) if m else url


def flatten(node):
    """Every element and non-blank text under node, in document order."""
    for c in node.children:
        if isinstance(c, Node):
            yield c
            yield from flatten(c)
        elif c.strip():
            yield c


def loc_targets(root):
    """Typst's "loc-n" ids on a page, each to the id of the anchor it stands
    for: an empty <span id="loc-n"> just before the anchor (a link to a
    target's label), or a heading's own id (the anchors just before it)."""
    nodes = list(flatten(root))
    out = {}
    for i, n in enumerate(nodes):
        if not isinstance(n, Node) or not (n.get("id") or "").startswith("loc-"):
            continue
        found = None
        if re.fullmatch(r"h[1-6]", n.tag):
            j = i - 1
            while j >= 0 and is_loc_span(nodes[j]):
                j -= 1
            if j >= 0 and is_anchor(nodes[j]):
                found = nodes[j].get("id")
        elif n.tag == "span" and not n.children:
            j = i + 1
            while j < len(nodes) and is_loc_span(nodes[j]):
                j += 1
            if j < len(nodes) and is_anchor(nodes[j]):
                found = nodes[j].get("id")
        if found:
            out[n.get("id")] = found
    return out


def is_loc_span(n):
    return isinstance(n, Node) and n.tag == "span" and not n.children and (n.get("id") or "").startswith("loc-")


def split_id(html_id):
    """(slug, n) from an anchor's id: "<slug>" or "<slug>~n" (refs.typ)."""
    s, _, n = html_id.partition("~")
    return s, int(n) if n else 1


# --- Entries ----------------------------------------------------------------


def events(node, r):
    """The chapter's content as a flat list of events: ("anchor", id),
    ("alias", id) for an entry's own id after its heading, ("heading", level,
    title), ("text", markdown) and ("row", ids, title, markdown) for a row of
    a post-8th table."""
    run = []

    def flush():
        b = r.blocks(run)
        run.clear()
        if b.strip():
            yield ("text", b)

    for c in node.children:
        if isinstance(c, str):
            run.append(c)
            continue
        if c.get("data-pagefind-ignore") is not None or c.tag in ("details", "nav", "script"):
            continue
        has_targets = c.find(lambda x: is_anchor(x) or re.fullmatch(r"h[1-6]", x.tag))
        if not is_block(c) and not is_anchor(c) and not has_targets:
            run.append(c)
            continue
        yield from flush()
        if is_anchor(c):
            yield ("alias" if "alias" in c.classes else "anchor", c.get("id"))
        elif re.fullmatch(r"h[1-6]", c.tag):
            yield ("heading", int(c.tag[1]), clean(r.inline(c)))
        elif c.tag == "table" and c.find(is_anchor):
            yield from table_rows(c, r)
        elif has_targets:
            yield from events(c, r)
        else:
            b = r.block(c)
            if b.strip():
                yield ("text", b)
    yield from flush()


def table_rows(table, r):
    """A post-8th table's rows, each anchored row with the unanchored rows
    after it (the other classes of a merged description)."""
    rs = list(rows(table))
    head = [unbold(r.cell(c)) for c in cells(rs[0])]
    groups = []
    for row in rs[1:]:
        ids = [a.get("id") for a in row.find_all(is_anchor)]
        if ids or not groups:
            groups.append((ids, [cells(row)]))
        else:
            groups[-1][1].append(cells(row))
    for ids, grid in groups:
        first = grid[0]
        named = dict(zip(head, first))
        title = unbold(clean(r.inline(named.get("Title", first[0]))))
        desc = named.get("Description")
        parts = [f"**{title}**"]
        if desc is not None:
            d = clean(r.blocks(desc.children))
            if d and d != "–":
                parts.append(d)
        others = [h for h in head if h not in ("Title", "Description")]
        lines = []
        for i, cs in enumerate(grid):
            if i == 0:
                vals = [r.cell(named[h]) for h in others if h in named]
            else:
                vals = [r.cell(c) for c in cs][-len(others):]
            lines.append("- " + "; ".join(f"{h}: {v}" for h, v in zip(others, vals)))
        parts.append("\n".join(lines))
        yield ("row", ids, title, "\n\n".join(parts))


def targets(query):
    """(slug, n, kind, page) of each target in a book's `typst eval` output,
    the nth of its slug in the book, leaving out the index chapter's, which
    is only in the PDF (so not counted by the site's anchors either)."""
    chapter, seen = None, {}
    for value, page in query:
        if "chapter" in value:
            chapter = value["chapter"]
        elif "anchor" in value and chapter != "index":
            s = value["anchor"]
            seen[s] = seen.get(s, 0) + 1
            yield s, seen[s], value.get("kind", "heading"), page


def shared_marks(query):
    """(path, probe, html id) of each mark of shared content in a book's
    `typst eval` output (refs.typ's shared-from): the file at `path` is
    printed in the entry of that target. A mark's `after` is 0 for the target
    it is in (the last one before it), n for the nth entry after it (counting
    only each entry's first target, not an alias)."""
    chapter, seen, order = None, {}, []  # order: (html id, second) in document order
    marks = []  # (path, probe, after, position in order)
    for value, _ in query:
        if "chapter" in value:
            chapter = value["chapter"]
        elif chapter == "index":
            continue
        elif "anchor" in value:
            s = value["anchor"]
            seen[s] = seen.get(s, 0) + 1
            order.append((html_id(s, seen[s]), value.get("second", False)))
        elif "shared" in value:
            marks.append((value["shared"], value.get("probe"), value.get("after", 0), len(order)))
    for path, probe, after, at in marks:
        if after == 0:
            if at > 0:
                yield path, probe, order[at - 1][0], False
            continue
        firsts = [i for i, second in order[at:] if not second]
        if len(firsts) >= after:
            yield path, probe, firsts[after - 1], True


def words(s):
    """The words of Markdown text, lower case, without link targets, tags,
    comments or headings' marks: to find one text in another."""
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"\]\([^)]*\)", "]", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.findall(r"[^\W_]+", s.lower())


def owner_entry(path, probe, marked, entries):
    """The entry of the file's owner (the book in `path`) that prints it,
    among `entries` (the owner's): the one with the marked entry's slug, for a
    whole entry rendered from the file, else the one whose text starts the
    same as the file's (its `probe`)."""
    if marked is not None:
        # "Assassin by Level" (by-level-entry, #600) is printed from Assassin's file.
        slug = marked["ref"].split(":", 1)[1].split("~")[0].removesuffix("-by-level")
        same = [e for e in entries if any(r.split(":", 1)[1].split("~")[0] == slug for r in [e["ref"]] + e["aliases"])]
        if len(same) == 1:
            return same[0]
        if same:
            return max(same, key=lambda e: difflib.SequenceMatcher(None, e["text"][:500], marked["text"][:500]).ratio())
    if probe:
        # A file that starts with a heading: the owner's entry for it.
        m = re.match(r"\s*(?:#{1,6} +(.+)|<h[1-6][^>]*>(.+?)</h[1-6]>)", probe)
        if m:
            slug = "-".join(words(m.group(1) or m.group(2)))
            same = [e for e in entries if any(r.split(":", 1)[1].split("~")[0] == slug for r in [e["ref"]] + e["aliases"])]
            if len(same) == 1:
                return same[0]
        lines = [l for l in probe.split("\n") if not re.match(r"\s*(#|<h[1-6])", l)]
        w = words("\n".join(lines))[:12]
        if len(w) >= 4:
            needle = " " + " ".join(w) + " "
            found = [e for e in entries if needle in " " + " ".join(words(e["text"])) + " "]
            if found:
                return min(found, key=lambda e: len(e["text"]))
    return None


def html_id(slug, n):
    return slug if n == 1 else f"{slug}~{n}"


def book_entries(book, chapters, pages, site_url, query):
    """A book's entries, from its chapters' parsed pages."""
    records = {(s, n): (kind, page) for s, n, kind, page in targets(query)}
    entries = []
    for ch in chapters:
        if ch not in pages:
            continue
        main = pages[ch].find(lambda n: n.tag == "main")
        page = main.find(lambda n: "page" in n.classes) or main
        url = f"{site_url}{book}/{ch}.html"
        r = Renderer(url, LOC_IDS)
        stack = []  # open heading entries, innermost last
        pending, current = [], None
        chapter_title = None

        def new_entry(ids, title, level):
            kind, pdf_page = records.get(split_id(ids[0]), ("heading", None))
            e = {
                "_ids": list(ids),
                "_parent": stack[-1] if stack else None,
                "_children": [],
                "book": book,
                "chapter": chapter_title,
                "title": title,
                "kind": kind,
                "level": level,
                "_page": url,
                "pdf_page": pdf_page,
                "text": "",
            }
            if e["_parent"]:
                e["_parent"]["_children"].append(e)
            entries.append(e)
            return e

        for ev in events(page, r):
            if ev[0] == "alias" and current is not None:
                current["_ids"].append(ev[1])
            elif ev[0] in ("anchor", "alias"):
                pending.append(ev[1])
            elif ev[0] == "heading":
                level, title = ev[1], ev[2]
                if chapter_title is None:
                    chapter_title = title
                while stack and stack[-1]["level"] >= level:
                    stack.pop()
                if pending:
                    current = new_entry(pending, title, level)
                    stack.append(current)
                else:
                    current = None  # a heading that isn't a target (the chapter's title)
                pending = []
            elif ev[0] == "row":
                _, ids, title, md = ev
                e = new_entry(ids, title, (stack[-1]["level"] + 1) if stack else 7)
                e["text"] = md
                pending = []
            elif ev[0] == "text":
                if pending:
                    # A target that isn't followed by a heading: it starts here.
                    current = new_entry(pending, pending[0], 7)
                    pending = []
                if current is not None:
                    current["text"] = (current["text"] + "\n\n" + ev[1]).strip()

    # Each entry's ref: its own `id` or heading label where it has one (a
    # slug of its own, unlike a title the book may use twice), else its title's.
    for e in entries:
        ids = e["_ids"]
        own = next((i for i in ids[1:] if "~" not in i), ids[0])
        e["ref"] = f"{book}:{own}"
        e["aliases"] = [f"{book}:{i}" for i in ids if i != own]
        e["url"] = f"{e.pop('_page')}#{own}"
        e["text"] = e["text"].replace(HERE, e["url"])
    for e in entries:
        p = e.pop("_parent")
        e["parent"] = p["ref"] if p else None
        e["children"] = [c["ref"] for c in e.pop("_children")]
    return entries


LOC_IDS = {}  # (page, "loc-n") → the id of its target's anchor


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True, type=pathlib.Path)
    ap.add_argument("--queries", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--books", nargs="*")
    ap.add_argument("--edition", required=True)
    ap.add_argument("--date", default="")
    ap.add_argument("--commit", default="")
    ap.add_argument("--site-url", required=True)
    ap.add_argument("--glossary", type=pathlib.Path)
    ap.add_argument("--strict", action="store_true", help="fail when a target has no entry, an anchor is no target or a link to the site doesn't resolve")
    a = ap.parse_args()
    site_url = a.site_url.rstrip("/") + "/"
    books = a.books or sorted(p.stem for p in a.queries.glob("*.json"))

    # Chapters, in order, from each book's index page.
    catalogue, chapters = [], {}
    for book in books:
        idx = parse(a.site / book / "index.html")
        main = idx.find(lambda n: n.tag == "main")
        title = clean(Renderer("", {}).inline(main.find(lambda n: n.tag in ("h1", "h2"))))
        links = [
            n.get("href")
            for n in main.find_all(lambda n: n.tag == "a" and n.get("href", "").endswith(".html"))
            if "/" not in n.get("href") and n.get("href") != "index.html"
        ]
        chapters[book] = list(dict.fromkeys(h[:-5] for h in links))
        pdf = main.find(lambda n: n.tag == "a" and n.get("href", "").endswith(".pdf"))
        catalogue.append(
            {
                "book": book,
                "title": title,
                "url": f"{site_url}{book}/",
                "pdf_url": f"{site_url}{book}/{pdf.get('href')}" if pdf else None,
                "chapters": [],
            }
        )

    # Every chapter's page, parsed once, and Typst's "loc-n" ids on it.
    pages = {}
    for book in books:
        pages[book] = {}
        for ch in chapters[book]:
            p = a.site / book / f"{ch}.html"
            if p.exists():
                pages[book][ch] = parse(p)
                for loc, target in loc_targets(pages[book][ch]).items():
                    LOC_IDS[(f"{book}/{ch}.html", loc)] = target

    entries, queries = [], {}
    for book in books:
        queries[book] = json.loads((a.queries / f"{book}.json").read_text())
        entries += book_entries(book, chapters[book], pages[book], site_url, queries[book])

    # Each entry's references: the links in its text to an anchor on the site.
    by_anchor = {}  # (page, anchor id) → the entry's ref
    for e in entries:
        key = page_key(e["url"])
        for ref in [e["ref"]] + e["aliases"]:
            by_anchor[(key, ref.split(":", 1)[1])] = e["ref"]
    refs_in, unresolved = {}, []
    link = re.compile(r"\]\((" + re.escape(site_url) + r"[^)\s#]*)#([^)\s]+)\)")
    for e in entries:
        outs = []
        for url, frag in link.findall(e["text"]):
            ref = by_anchor.get((page_key(url), frag))
            if ref is None:
                unresolved.append(f"{e['ref']}: {url}#{frag}")
            elif ref != e["ref"] and ref not in outs:
                outs.append(ref)
                refs_in.setdefault(ref, []).append(e["ref"])
        e["refs_out"] = outs
        e["text_hash"] = hashlib.sha256(e["text"].encode()).hexdigest()[:16]

    # Shared content (#161): the entries in several books that print one
    # file, from shared-from's marks, with the owner's own entry for it; and,
    # for text copied rather than included, the entries with the same text.
    by_id = {}  # (book, html id) → entry
    for e in entries:
        for ref in [e["ref"]] + e["aliases"]:
            by_id[(e["book"], ref.split(":", 1)[1])] = e
    groups = {}  # path → [entry], in order
    probes, whole = {}, {}
    for book in books:
        for path, probe, hid, is_whole in shared_marks(queries[book]):
            e = by_id.get((book, hid))
            if e is None:
                continue
            g = groups.setdefault(path, [])
            if e not in g:
                g.append(e)
            probes.setdefault(path, probe)
            if is_whole:
                whole.setdefault(path, e)
    for path, g in groups.items():
        owner = path.split("/")[2] if path.startswith("/books/") else None
        if owner in queries and not any(e["book"] == owner for e in g):
            o = owner_entry(path, probes.get(path), whole.get(path), [e for e in entries if e["book"] == owner])
            if o is not None:
                g.insert(0, o)
    by_hash = {}
    for e in entries:
        if len(e["text"]) > 80:
            by_hash.setdefault(e["text_hash"], []).append(e)
    also = {id(e): [] for e in entries}
    for g in list(groups.values()) + list(by_hash.values()):
        for e in g:
            for o in g:
                if o["book"] != e["book"] and o not in also[id(e)]:
                    also[id(e)].append(o)
    order = {b: i for i, b in enumerate(books)}
    for e in entries:
        others = sorted(also[id(e)], key=lambda o: order.get(o["book"], len(order)))
        e["also_in"] = [{"book": o["book"], "ref": o["ref"], "pdf_page": o["pdf_page"]} for o in others]
        e["edition"] = a.edition

    # Each book's table of contents: its level-2 and level-3 headings.
    for c in catalogue:
        chap = {}
        for e in entries:
            if e["book"] != c["book"] or e["kind"] == "post-8th-ability":
                continue
            ch = chap.setdefault(e["chapter"], {"title": e["chapter"], "url": e["url"].split("#")[0], "sections": []})
            if e["level"] in (2, 3):
                ch["sections"].append({"ref": e["ref"], "title": e["title"], "level": e["level"], "url": e["url"]})
        c["chapters"] = list(chap.values())

    a.out.mkdir(parents=True, exist_ok=True)
    keys = ["ref", "aliases", "book", "chapter", "title", "kind", "level", "parent", "children", "url", "pdf_page", "edition", "refs_out", "also_in", "text_hash", "text"]
    with (a.out / "entries.jsonl").open("w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps({k: e[k] for k in keys}, ensure_ascii=False) + "\n")
    (a.out / "books.json").write_text(json.dumps(catalogue, ensure_ascii=False, indent=1))
    (a.out / "refs_in.json").write_text(json.dumps(refs_in, ensure_ascii=False, indent=1))
    if a.glossary:
        (a.out / "glossary.md").write_text(a.glossary.read_text(encoding="utf-8"))
    (a.out / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": SCHEMA_VERSION,
                "edition": a.edition,
                "date": a.date,
                "commit": a.commit,
                "site_url": site_url,
                "books": books,
                "entries": len(entries),
            },
            indent=1,
        )
    )

    # Every target the books declare should be an entry, and every anchor on
    # the site a target (else the site's ids and the PDF's targets disagree).
    missing, unknown = [], []
    for book in books:
        declared = {html_id(s, n) for s, n, _, _ in targets(queries[book])}
        found = {r.split(":", 1)[1] for e in entries if e["book"] == book for r in [e["ref"]] + e["aliases"]}
        missing += [f"{book}:{s}" for s in sorted(declared - found)]
        unknown += [f"{book}:{s}" for s in sorted(found - declared)]
    left = [f"{e['ref']}: #loc-" for e in entries if "#loc-" in e["text"]]
    left += [f"{e['ref']}: a picture without its link" for e in entries if HERE in e["text"]]
    print(
        f"rules index: {len(entries)} entries in {len(books)} books, {len(missing)} targets missing, "
        f"{len(unknown)} anchors not targets, {len(unresolved)} links unresolved, {len(left)} with #loc- ids",
        file=sys.stderr,
    )
    for label, items in (("missing", missing), ("not a target", unknown), ("unresolved", unresolved), ("loc id", left)):
        for m in items[:20]:
            print(f"  {label}: {m}", file=sys.stderr)
    return 1 if a.strict and (missing or unknown or unresolved or left) else 0


if __name__ == "__main__":
    sys.exit(main())
