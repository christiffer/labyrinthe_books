"""Build the rules index (#504): every reference target of every book as an
entry the chat server reads, from the web site's HTML and `typst eval`.

    python3 -I scripts/rules_index.py --site build/site --queries <dir> \
        --out build/index --edition v26.12.1 --commit <sha> --site-url <url>

--site     a built site (scripts/site.sh). Each target is an empty
           <div id="<slug>" class="anchor"> just before its heading, or in the
           first cell of its row in a post-8th table (books/lib/refs.typ).
--queries  <book>.json per book: `typst eval` of each target's metadata and
           its page in the PDF, with the chapter markers (scripts/rules-index.sh).
--books    the books in order (default: every <book>.json, sorted).

Writes to --out: manifest.json, books.json, entries.jsonl, refs_in.json and
glossary.md (from --glossary). See docs/architecture/rules_index.md.
"""

import argparse
import hashlib
import html
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "input", "hr", "use", "path"}
SCHEMA_VERSION = 1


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


class Renderer:
    """Renders HTML as Markdown. Links within the site become absolute URLs,
    with Typst's "loc-n" ids replaced by the target's slug where known."""

    def __init__(self, page_url, loc_slugs):
        self.page_url, self.loc_slugs = page_url, loc_slugs
        self.links = []  # (book, slug) of each reference

    def href(self, h):
        if re.match(r"^[a-z]+:", h):
            return h
        path, _, frag = h.partition("#")
        url = (
            self.page_url.rsplit("/", 1)[0] + "/" + path if path else self.page_url
        )
        url = normalise(url)
        if frag:
            frag = self.loc_slugs.get((page_key(url), frag), frag)
            self.links.append((page_key(url), frag))
            url += "#" + frag
        return url

    def inline(self, n):
        if isinstance(n, str):
            return re.sub(r"\s+", " ", n.replace("*", r"\*"))
        if is_anchor(n) or n.get("data-pagefind-ignore") is not None:
            return ""
        inner = "".join(self.inline(c) for c in n.children)
        t = n.tag
        if t == "br":
            return "\\\n"
        if t in ("strong", "b"):
            return wrap("**", inner)
        if t in ("em", "i"):
            return wrap("*", inner)
        if t == "a" and n.get("href"):
            return f"[{inner.strip()}]({self.href(n.get('href'))})" if inner.strip() else ""
        if t == "svg":
            return "[figure]"
        if t == "img":
            return f"[image: {n.get('alt')}]" if n.get("alt") else "[image]"
        if t in ("p", "div") and n.parent is not None:
            # Block content inside a cell or a list item.
            return inner.strip() + "\n\n"
        return inner

    def block(self, n):
        """Markdown for a block element (no anchors inside)."""
        if isinstance(n, str):
            s = re.sub(r"\s+", " ", n).strip()
            return s.replace("*", r"\*")
        t = n.tag
        if is_anchor(n):
            return ""
        if re.fullmatch(r"h[1-6]", t):
            return "#" * int(t[1]) + " " + self.inline(n).strip()
        if t == "table":
            return self.table(n)
        if t in ("ul", "ol"):
            out = []
            for i, li in enumerate(c for c in n.children if isinstance(c, Node) and c.tag == "li"):
                mark = f"{i + 1}." if t == "ol" else "-"
                body = clean(self.inline(li)).replace("\n", "\n   ")
                out.append(f"{mark} {body}")
            return "\n".join(out)
        if t == "blockquote":
            return "\n".join("> " + l for l in clean(self.blocks(n.children)).split("\n"))
        if t == "p":
            return clean(self.inline(n))
        if t == "svg":
            return "[figure]"
        if t in ("div", "section", "figure", "span", "em"):
            return self.blocks(n.children)
        return clean(self.inline(n))

    def blocks(self, nodes):
        return "\n\n".join(b for b in (self.block(c) for c in nodes) if b.strip())

    def cell(self, c, paragraphs=False):
        s = clean(self.inline(c))
        if paragraphs:
            return s
        return s.replace("\n\n", " ").replace("\\\n", " ").replace("\n", " ").replace("|", r"\|")

    def table(self, n):
        rows = list(n.find_all(lambda x: x.tag == "tr"))
        grid = [[c for c in r.children if isinstance(c, Node) and c.tag in ("td", "th")] for r in rows]
        spans = any(c.get("colspan") or c.get("rowspan") for r in grid for c in r)
        widths = {len(r) for r in grid}
        if not spans and len(widths) == 1 and grid:
            head = [self.cell(c) for c in grid[0]]
            out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
            out += ["| " + " | ".join(self.cell(c) for c in r) + " |" for r in grid[1:]]
            return "\n".join(out)
        # A table with merged cells (a spell's stats): a line per row.
        return "\n".join(" · ".join(x for x in (self.cell(c, True) for c in r) if x) for r in grid)


def unbold(s):
    return re.sub(r"^\*\*(.*)\*\*$", r"\1", s.strip())


def wrap(mark, s):
    if not s.strip():
        return s
    lead, core, trail = re.match(r"(\s*)(.*?)(\s*)$", s, re.S).groups()
    return f"{lead}{mark}{core}{mark}{trail}"


def clean(s):
    s = re.sub(r"[ \t]+\n", "\n", s)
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


# --- Entries ----------------------------------------------------------------


def events(node, r):
    """The chapter's content as a flat list of events: ("anchor", slug),
    ("heading", level, title), ("text", markdown) and ("row", slugs, title,
    markdown) for a row of a post-8th table."""
    for c in node.children:
        if isinstance(c, str):
            if c.strip():
                yield ("text", r.block(c))
            continue
        if c.get("data-pagefind-ignore") is not None or c.tag in ("details", "nav", "script"):
            continue
        if is_anchor(c):
            yield ("anchor", c.get("id"))
        elif re.fullmatch(r"h[1-6]", c.tag):
            yield ("heading", int(c.tag[1]), clean(r.inline(c)))
        elif c.tag == "table" and c.find(is_anchor):
            yield from table_rows(c, r)
        elif c.tag in ("div", "section") and c.find(lambda x: is_anchor(x) or re.fullmatch(r"h[1-6]", x.tag)):
            yield from events(c, r)
        else:
            b = r.block(c)
            if b.strip():
                yield ("text", b)


def table_rows(table, r):
    """A post-8th table's rows, each anchored row with the unanchored rows
    after it (the other classes of a merged description)."""
    rows = list(table.find_all(lambda x: x.tag == "tr"))
    head = [unbold(r.cell(c)) for c in rows[0].children if isinstance(c, Node) and c.tag in ("th", "td")]
    groups = []
    for row in rows[1:]:
        cells = [c for c in row.children if isinstance(c, Node) and c.tag in ("td", "th")]
        slugs = [a.get("id") for a in row.find_all(is_anchor)]
        if slugs or not groups:
            groups.append((slugs, [cells]))
        else:
            groups[-1][1].append(cells)
    for slugs, grid in groups:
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
        for i, cells in enumerate(grid):
            if i == 0:
                vals = [r.cell(named[h]) for h in others if h in named]
            else:
                vals = [r.cell(c) for c in cells][-len(others):]
            lines.append("- " + "; ".join(f"{h}: {v}" for h, v in zip(others, vals)))
        parts.append("\n".join(lines))
        yield ("row", slugs, title, "\n\n".join(parts))


def targets(query):
    """(slug, kind, page) of each target in a book's `typst eval` output,
    leaving out the index chapter's, which is only in the PDF."""
    chapter = None
    for value, page in query:
        if "chapter" in value:
            chapter = value["chapter"]
        elif chapter != "index":
            yield value["anchor"], value.get("kind", "heading"), page


def book_entries(book, chapters, site, site_url, query, loc_slugs, renderer_links):
    kinds, pages = {}, {}
    for slug, kind, page in targets(query):
        kinds.setdefault(slug, kind)
        pages.setdefault(slug, page)
    entries, seen_refs = [], {}
    for ch in chapters:
        path = site / book / f"{ch}.html"
        if not path.exists():
            continue
        main = parse(path).find(lambda n: n.tag == "main")
        page = main.find(lambda n: "page" in n.classes) or main
        url = f"{site_url}{book}/{ch}.html"
        r = Renderer(url, loc_slugs)
        stack = []  # open heading entries, innermost last
        pending, current = [], None

        def new_entry(slugs, title, level, chapter_title):
            ref = f"{book}:{slugs[0]}"
            n = seen_refs[ref] = seen_refs.get(ref, 0) + 1
            if n > 1:
                # A title two targets share: refs.typ can't link to either,
                # but each is still an entry.
                ref += f"~{n}"
            e = {
                "ref": ref,
                "aliases": [f"{book}:{s}" for s in slugs[1:]],
                "book": book,
                "chapter": chapter_title,
                "title": title,
                "kind": kinds.get(slugs[0], "heading"),
                "level": level,
                "url": f"{url}#{slugs[0]}",
                "pdf_page": pages.get(slugs[0]),
                "parent": stack[-1]["ref"] if stack else None,
                "children": [],
                "text": "",
                "_links": [],
            }
            if e["parent"]:
                stack[-1]["children"].append(e["ref"])
            entries.append(e)
            return e

        chapter_title = None
        evs = list(events(page, r))
        i = 0
        while i < len(evs):
            ev = evs[i]
            if ev[0] == "anchor":
                pending.append(ev[1])
            elif ev[0] == "heading":
                level, title = ev[1], ev[2]
                if chapter_title is None:
                    chapter_title = title
                # Anchors just after the heading (an entry's `id`) are its aliases.
                # Not when another heading follows them: they are its own.
                j = i + 1
                while j < len(evs) and evs[j][0] == "anchor":
                    j += 1
                if j >= len(evs) or evs[j][0] != "heading":
                    pending += [ev[1] for ev in evs[i + 1 : j]]
                    i = j - 1
                while stack and stack[-1]["level"] >= level:
                    stack.pop()
                if pending:
                    current = new_entry(pending, title, level, chapter_title)
                    stack.append(current)
                else:
                    current = None  # a heading that isn't a target (the chapter's title)
                pending = []
            elif ev[0] == "row":
                _, slugs, title, md = ev
                links_before = len(r.links)
                e = new_entry(slugs, title, (stack[-1]["level"] + 1) if stack else 7, chapter_title)
                e["text"] = md
                e["_links"] = r.links[links_before:]
                pending = []
            elif ev[0] == "text":
                if pending:
                    # A target that isn't followed by a heading: it starts here.
                    current = new_entry(pending, pending[0], 7, chapter_title)
                    pending = []
                if current is not None:
                    current["text"] = (current["text"] + "\n\n" + ev[1]).strip()
            i += 1
        renderer_links.extend(r.links)
        # Each entry's references: the links in its own text.
        for e in entries:
            if e["book"] == book and not e["_links"] and e["text"]:
                e["_links"] = [(page_key(u), f) for u, f in re.findall(r"\]\(([^)#]+)#([^)]+)\)", e["text"])]
    return entries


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
    ap.add_argument("--strict", action="store_true", help="fail when a target has no entry")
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

    # Typst's "loc-n" ids, per page, mapped to the slug of the anchor beside them.
    loc_slugs = {}
    for book in books:
        for ch in chapters[book]:
            p = a.site / book / f"{ch}.html"
            if not p.exists():
                continue
            text = p.read_text(encoding="utf-8")
            key = f"{book}/{ch}.html"
            for m in re.finditer(r'<span id="(loc-\d+)"></span><div id="([^"]+)" class="anchor">', text):
                loc_slugs[(key, m.group(1))] = m.group(2)
            for m in re.finditer(r'<div id="([^"]+)" class="anchor"></div>(?:<div id="[^"]+" class="anchor"></div>)*<h[1-6] id="(loc-\d+)"', text):
                loc_slugs[(key, m.group(2))] = m.group(1)

    entries, links = [], []
    for book in books:
        query = json.loads((a.queries / f"{book}.json").read_text())
        entries += book_entries(book, chapters[book], a.site, site_url, query, loc_slugs, links)

    # Refs: (page, slug) → the entry's ref, for refs_out / refs_in.
    by_page_slug = {}
    for e in entries:
        key = page_key(e["url"])
        for ref in [e["ref"]] + e["aliases"]:
            by_page_slug[(key, ref.split(":", 1)[1])] = e["ref"]
    refs_in = {}
    for e in entries:
        outs = []
        for key, slug in e.pop("_links"):
            ref = by_page_slug.get((key, slug))
            if ref and ref != e["ref"] and ref not in outs:
                outs.append(ref)
                refs_in.setdefault(ref, []).append(e["ref"])
        e["refs_out"] = outs
        e["text_hash"] = hashlib.sha256(e["text"].encode()).hexdigest()[:16]

    # The same text in several books: shared content.
    by_hash = {}
    for e in entries:
        if len(e["text"]) > 80:
            by_hash.setdefault(e["text_hash"], set()).add(e["book"])
    for e in entries:
        e["also_in"] = sorted(by_hash.get(e["text_hash"], set()) - {e["book"]})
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

    # Every target the books declare should be an entry.
    missing = []
    for book in books:
        query = json.loads((a.queries / f"{book}.json").read_text())
        declared = {slug for slug, _, _ in targets(query)}
        found = {r.split(":", 1)[1] for e in entries if e["book"] == book for r in [e["ref"]] + e["aliases"]}
        missing += [f"{book}:{s}" for s in sorted(declared - found)]
    print(f"rules index: {len(entries)} entries in {len(books)} books, {len(missing)} targets missing", file=sys.stderr)
    for m in missing[:50]:
        print(f"  missing: {m}", file=sys.stderr)
    return 1 if missing and a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
