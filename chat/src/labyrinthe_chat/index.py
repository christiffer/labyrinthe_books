"""The rules index (scripts/rules_index.py) in memory: entries by ref, the
catalogue, the references to each entry and a full-text search."""

from __future__ import annotations

import difflib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

# The longest text read_entry returns with an entry's sub-entries included;
# past it, the sub-entries are listed instead (each one readable on its own).
FULL_TEXT_LIMIT = 40_000

STOPWORDS = frozenset(
    "a an and are as at be by for from has have he his in is it its of on or "
    "that the their them they this to was were will with".split()
)


def tokens(text: str) -> list[str]:
    """Lower-case words, each reduced to a crude stem, stopwords dropped."""
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOPWORDS:
            continue
        out.append(stem(w))
    return out


def stem(w: str) -> str:
    """A light English stemmer: enough that "spells" finds "spell" and
    "casting" finds "cast", without mangling setting names."""
    if len(w) <= 4 or w.isdigit():
        return w
    for suffix, keep in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            if suffix == "es" and not re.search(r"(s|x|z|ch|sh)es$", w):
                continue
            if suffix == "s" and w.endswith("ss"):
                continue
            return w[: -len(suffix)] + keep
    return w


def slugify(title: str) -> str:
    return re.sub(r"[^\w]+", "-", title.lower()).strip("-").replace("_", "-")


@dataclass
class Entry:
    ref: str
    aliases: list[str]
    book: str
    chapter: str | None
    title: str
    kind: str
    level: int
    parent: str | None
    children: list[str]
    url: str
    pdf_page: str | None
    edition: str
    refs_out: list[str]
    also_in: list[str]
    text_hash: str
    text: str


@dataclass
class Hit:
    entry: Entry
    score: float
    snippet: str


@dataclass
class RulesIndex:
    manifest: dict
    books: list[dict]
    entries: dict[str, Entry]
    refs_in: dict[str, list[str]]
    glossary: str
    aliases: dict[str, str] = field(default_factory=dict)
    by_title: dict[str, list[str]] = field(default_factory=dict)
    by_base_title: dict[str, list[str]] = field(default_factory=dict)
    _postings: dict[str, dict[str, float]] = field(default_factory=dict)
    _lengths: dict[str, int] = field(default_factory=dict)
    _avg_len: float = 1.0

    @property
    def edition(self) -> str:
        return self.manifest.get("edition", "")

    @property
    def book_ids(self) -> list[str]:
        return [b["book"] for b in self.books]

    @classmethod
    def load(cls, path: Path) -> "RulesIndex":
        manifest = json.loads((path / "manifest.json").read_text())
        books = json.loads((path / "books.json").read_text())
        refs_in = json.loads((path / "refs_in.json").read_text())
        glossary_path = path / "glossary.md"
        glossary = glossary_path.read_text() if glossary_path.exists() else ""
        entries = {}
        with (path / "entries.jsonl").open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = Entry(**json.loads(line))
                    entries[e.ref] = e
        index = cls(manifest, books, entries, refs_in, glossary)
        index._build()
        return index

    def _build(self) -> None:
        for e in self.entries.values():
            for a in e.aliases:
                self.aliases[a] = e.ref
            self.by_title.setdefault(e.title.lower(), []).append(e.ref)
            base = re.sub(r"\s*\(.*\)\s*$", "", e.title).lower()
            if base != e.title.lower():
                self.by_base_title.setdefault(base, []).append(e.ref)
        # BM25 over title (counted four times, so a name outweighs its
        # mentions), kind, book title and text.
        titles = {b["book"]: b["title"] for b in self.books}
        postings: dict[str, dict[str, float]] = defaultdict(dict)
        for e in self.entries.values():
            terms = Counter(tokens(e.title) * 4 + tokens(e.kind) + tokens(titles.get(e.book, "")) + tokens(e.text))
            self._lengths[e.ref] = sum(terms.values())
            for t, n in terms.items():
                postings[t][e.ref] = n
        self._postings = dict(postings)
        self._avg_len = sum(self._lengths.values()) / max(len(self._lengths), 1)

    # --- lookup ----------------------------------------------------------

    def resolve(self, ref: str) -> Entry | None:
        """An entry by ref ("<book>:<slug>"), alias, or exact title."""
        ref = ref.strip()
        if ref in self.entries:
            return self.entries[ref]
        if ref in self.aliases:
            return self.entries[self.aliases[ref]]
        # "<book>:<Title>" or a bare title: a unique match only.
        book, _, rest = ref.partition(":") if ":" in ref else ("", "", ref)
        if book and book in self.book_ids:
            slugged = f"{book}:{slugify(rest)}"
            if slugged in self.entries:
                return self.entries[slugged]
            if slugged in self.aliases:
                return self.entries[self.aliases[slugged]]
            candidates = [r for r in self.by_title.get(rest.lower(), []) if r.startswith(book + ":")]
        else:
            candidates = self.by_title.get(ref.lower(), [])
        return self.entries[candidates[0]] if len(candidates) == 1 else None

    def same_title(self, ref: str) -> list[Entry]:
        """Every entry whose title is the given one (several books, or a title a
        book uses more than once)."""
        title = ref.partition(":")[2] if ":" in ref and ref.split(":")[0] in self.book_ids else ref
        refs = self.by_title.get(title.strip().lower(), [])
        if not refs:
            refs = self.by_title.get(title.replace("-", " ").strip().lower(), [])
        return [self.entries[r] for r in refs]

    def closest(self, ref: str, n: int = 5) -> list[Entry]:
        """The entries whose titles are nearest to a name that matched none."""
        title = ref.partition(":")[2] if ":" in ref and ref.split(":")[0] in self.book_ids else ref
        title = title.replace("-", " ").lower()
        names = difflib.get_close_matches(title, list(self.by_title), n=n, cutoff=0.5)
        out = [self.entries[r] for name in names for r in self.by_title[name]]
        if len(out) < n:
            out += [h.entry for h in self.search(title, limit=n) if h.entry not in out]
        return out[:n]

    def full_text(self, e: Entry) -> tuple[str, list[Entry]]:
        """An entry's text with its sub-entries', in order. When that is over
        FULL_TEXT_LIMIT, its own text, and the sub-entries it leaves out."""
        parts: list[str] = []

        def walk(x: Entry, depth: int) -> None:
            if depth:
                parts.append("#" * min(x.level, 6) + " " + x.title)
            if x.text:
                parts.append(x.text)
            for c in x.children:
                if c in self.entries:
                    walk(self.entries[c], depth + 1)

        walk(e, 0)
        text = "\n\n".join(parts)
        if len(text) <= FULL_TEXT_LIMIT:
            return text, []
        return e.text, [self.entries[c] for c in e.children if c in self.entries]

    # --- search ----------------------------------------------------------

    def search(self, query: str, book: str | None = None, kind: str | None = None, limit: int = 10) -> list[Hit]:
        terms = list(dict.fromkeys(tokens(query)))
        if not terms:
            return []
        n_docs = len(self.entries)
        k1, b = 1.2, 0.75
        scores: dict[str, float] = defaultdict(float)
        for t in terms:
            posting = self._postings.get(t)
            if not posting:
                continue
            idf = math.log(1 + (n_docs - len(posting) + 0.5) / (len(posting) + 0.5))
            for ref, tf in posting.items():
                dl = self._lengths[ref]
                scores[ref] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / self._avg_len))
        # An exact title match comes first.
        # An exact title match comes first, then a title that is the query
        # with a qualifier: "Shatter" finds "Shatter (Touch)".
        q = query.strip().lower()
        for ref in self.by_title.get(q, []):
            scores[ref] += 1000
        for ref in self.by_base_title.get(q, []):
            scores[ref] += 500
        hits = []
        for ref, score in sorted(scores.items(), key=lambda kv: -kv[1]):
            e = self.entries[ref]
            if book and e.book != book:
                continue
            if kind and e.kind != kind:
                continue
            hits.append(Hit(e, score, snippet(e.text, terms)))
            if len(hits) >= limit:
                break
        return hits


def snippet(text: str, terms: list[str], width: int = 240) -> str:
    """About `width` characters of `text` around the first query term."""
    flat = re.sub(r"\s+", " ", text).strip()
    if len(flat) <= width:
        return flat
    pos = 0
    low = flat.lower()
    for t in terms:
        i = low.find(t)
        if i >= 0:
            pos = i
            break
    start = max(0, pos - width // 3)
    end = min(len(flat), start + width)
    return ("…" if start else "") + flat[start:end].strip() + ("…" if end < len(flat) else "")
