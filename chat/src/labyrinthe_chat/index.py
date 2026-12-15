"""The rules index (scripts/rules_index.py) in memory: entries by ref, the
catalogue, the references to each entry and a full-text search."""

from __future__ import annotations

import difflib
import functools
import json
import math
import re
import threading
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, get_args

import snowballstemmer

# The longest text read_entry returns in one call. An entry's sub-entries are
# included while the whole fits; past it, they are listed instead (each one
# readable on its own), and an entry whose own text is longer still is
# returned a part at a time (read_entry's `offset`).
FULL_TEXT_LIMIT = 40_000

# A query's distinct words past this many are ignored: a real question has a
# handful, and each one costs a pass over its postings.
MAX_TERMS = 32

# The kinds of entry (scripts/schemas/rules-index-entry.schema.json).
Kind = Literal[
    "heading",
    "class",
    "race",
    "race-table",
    "status",
    "power",
    "feature",
    "levelled",
    "stat",
    "guild",
    "table",
    "post-8th-ability",
]
KINDS: tuple[str, ...] = get_args(Kind)

# How much a book's entries weigh in the ranking. The Basic Handbook is the
# core rules, which most questions are about; the World of Primus books and
# Other Realms are setting (lore), whose sections share names with rules
# ("Life Points", "Death") without being the rule. Every other book is 1.
BOOK_WEIGHT = {
    "basic-handbook": 1.3,
    "world-of-primus-book-one": 0.75,
    "world-of-primus-book-two": 0.75,
    "world-of-primus-book-three": 0.75,
    "other-realms": 0.75,
}

STOPWORDS = frozenset(
    "a an and are as at be by can do does for from has have he his how i if in is it its "
    "me my of on or s that the their them they this to was were what when where which who "
    "why will with you your".split()
)

# Typographic quotes and dashes, folded to ASCII so that "Assassin’s Eye"
# and "Assassin's Eye" are one title.
_FOLD = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u2032": "'",
        "\u02bc": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u2033": '"',
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
    }
)

# A word: letters and digits in any script. Combining marks are part of a
# word too, for text written with decomposed accents.
WORD = re.compile(r"(?:[^\W_]|[\u0300-\u036f])+")


def normalise(text: str) -> str:
    """Text as it is compared: NFKC, typographic quotes and dashes as ASCII,
    accents stripped ("Accurséd" is "accursed"), case folded."""
    text = unicodedata.normalize("NFKC", text).translate(_FOLD)
    if not text.isascii():
        text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
        text = unicodedata.normalize("NFC", text)
    return text.casefold()


def normal_title(title: str) -> str:
    """A title as looked up: normalised, with its spaces collapsed."""
    return " ".join(normalise(title).split())


_stemmers = threading.local()


@functools.lru_cache(maxsize=65_536)
def stem(w: str) -> str:
    """The English (Porter2) Snowball stem of a normalised word: "cure",
    "cured" and "cures" are all "cure". Numbers are kept as they are."""
    if w.isdigit():
        return w
    st = getattr(_stemmers, "english", None)
    if st is None:  # the Snowball stemmers keep state: one per thread
        st = _stemmers.english = snowballstemmer.stemmer("english")
    return st.stemWord(w)


def tokens(text: str) -> list[str]:
    """Normalised words, each stemmed, stopwords dropped."""
    return [stem(w) for w in WORD.findall(normalise(text)) if w not in STOPWORDS]


@functools.lru_cache(maxsize=65_536)
def _word_stems(word: str) -> frozenset[str]:
    return frozenset(tokens(word))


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
    # The entries in other books that print the same content, each
    # {book, ref, pdf_page}. An index older than schema 2 lists books only.
    also_in: list[dict]
    text_hash: str
    text: str

    def __post_init__(self) -> None:
        self.also_in = [{"book": a, "ref": None, "pdf_page": None} if isinstance(a, str) else a for a in self.also_in]


@dataclass
class Hit:
    entry: Entry
    score: float
    snippet: str


@dataclass
class Page:
    """An entry's text as read_entry returns it: a part of it, from `offset`,
    and where the next part starts (None at the end)."""

    text: str
    left_out: list[Entry]
    offset: int
    next_offset: int | None
    total: int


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
            title = normal_title(e.title)
            self.by_title.setdefault(title, []).append(e.ref)
            base = re.sub(r"\s*\(.*\)\s*$", "", title)
            if base != title:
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

    def _split(self, ref: str) -> tuple[str, str]:
        """"<book>:<rest>" as (book, rest) when book is one; else ("", ref)."""
        book, sep, rest = ref.partition(":")
        return (book, rest) if sep and book in self.book_ids else ("", ref)

    def resolve(self, ref: str) -> Entry | None:
        """An entry by ref ("<book>:<slug>"), alias, or exact title (compared
        normalised: case, accents and typographic quotes don't count)."""
        ref = ref.strip()
        if ref in self.entries:
            return self.entries[ref]
        if ref in self.aliases:
            return self.entries[self.aliases[ref]]
        # "<book>:<Title>" or a bare title: a unique match only.
        book, rest = self._split(ref)
        if book:
            slugged = f"{book}:{slugify(rest)}"
            if slugged in self.entries:
                return self.entries[slugged]
            if slugged in self.aliases:
                return self.entries[self.aliases[slugged]]
            candidates = [r for r in self.by_title.get(normal_title(rest), []) if r.startswith(book + ":")]
        else:
            candidates = self.by_title.get(normal_title(ref), [])
        return self.entries[candidates[0]] if len(candidates) == 1 else None

    def same_title(self, ref: str) -> list[Entry]:
        """Every entry whose title is the given one (several books, or a title a
        book uses more than once)."""
        title = self._split(ref.strip())[1]
        refs = self.by_title.get(normal_title(title), [])
        if not refs:
            refs = self.by_title.get(normal_title(title.replace("-", " ")), [])
        return [self.entries[r] for r in refs]

    def closest(self, ref: str, n: int = 5) -> list[Entry]:
        """The entries whose titles are nearest to a name that matched none."""
        title = normal_title(self._split(ref.strip())[1].replace("-", " "))[:200]
        names = difflib.get_close_matches(title, list(self.by_title), n=n, cutoff=0.5)
        out = [self.entries[r] for name in names for r in self.by_title[name]]
        if len(out) < n:
            out += [h.entry for h in self.search(title, limit=n) if h.entry not in out]
        return out[:n]

    def parent_of(self, e: Entry) -> Entry | None:
        return self.entries.get(e.parent) if e.parent else None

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

    def read(self, e: Entry, offset: int = 0) -> Page:
        """full_text, a part of at most FULL_TEXT_LIMIT characters at a time:
        the part starting at `offset`, ending at a paragraph or line break
        where there is one in its second half."""
        text, left_out = self.full_text(e)
        total = len(text)
        offset = max(0, min(offset, total))
        end = offset + FULL_TEXT_LIMIT
        if end >= total:
            return Page(text[offset:], left_out, offset, None, total)
        cut = -1
        for sep in ("\n\n", "\n"):
            cut = text.rfind(sep, offset + FULL_TEXT_LIMIT // 2, end)
            if cut > 0:
                break
        end = cut if cut > 0 else end
        return Page(text[offset:end].rstrip(), left_out, offset, end, total)

    # --- search ----------------------------------------------------------

    def _tiebreak(self, e: Entry) -> float:
        """Between entries that match by title: the core rules before lore,
        shallower headings before deeper ones, and a book's first entry of a
        title before its repeats ("life-points~2")."""
        return 100 * BOOK_WEIGHT.get(e.book, 1.0) - 10 * min(e.level, 9) - (5 if "~" in e.ref else 0)

    def search(self, query: str, book: str | None = None, kind: str | None = None, limit: int = 10) -> list[Hit]:
        query = query[:1000]  # the server caps it lower; this guards other callers
        # Only words the index has count, and no more than MAX_TERMS of them.
        terms = [t for t in dict.fromkeys(tokens(query)) if t in self._postings][:MAX_TERMS]
        n_docs = len(self.entries)
        k1, b = 1.2, 0.75
        scores: dict[str, float] = defaultdict(float)
        for t in terms:
            posting = self._postings[t]
            idf = math.log(1 + (n_docs - len(posting) + 0.5) / (len(posting) + 0.5))
            for ref, tf in posting.items():
                dl = self._lengths[ref]
                scores[ref] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / self._avg_len))
        for ref in scores:
            scores[ref] *= BOOK_WEIGHT.get(self.entries[ref].book, 1.0)
        # An exact title match comes first, then a title that is the query
        # with a qualifier: "Shatter" finds "Shatter (Touch)".
        q = normal_title(query)
        for ref in self.by_title.get(q, []):
            scores[ref] += 1000 + self._tiebreak(self.entries[ref])
        for ref in self.by_base_title.get(q, []):
            scores[ref] += 500 + self._tiebreak(self.entries[ref])
        hits = []
        for ref, score in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0])):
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
    """About `width` characters of `text` around the first word whose stem is
    one of `terms` (stems the index has: see search)."""
    flat = re.sub(r"\s+", " ", text).strip()
    if len(flat) <= width:
        return flat
    pos = 0
    wanted = set(terms)
    if wanted:
        for m in WORD.finditer(flat):
            if not wanted.isdisjoint(_word_stems(m.group())):
                pos = m.start()
                break
    start = max(0, pos - width // 3)
    end = min(len(flat), start + width)
    return ("…" if start else "") + flat[start:end].strip() + ("…" if end < len(flat) else "")
