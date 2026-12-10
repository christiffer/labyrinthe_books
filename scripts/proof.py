"""Proofread a transcribed book against its source rulebook, word by word.

Usage: proof.py BOOK_PDF SOURCE_PDF FIRST-LAST [--context N] [--max N]

Takes the words of the source's PDF pages FIRST to LAST, finds the stretch of
the built book they were transcribed into, and prints only the differences:

    p.6  ...per location dexterity [-ac-] {+armour class+} 1 26 9...

[-...-] is in the source but not the book, {+...+} is in the book but not the
source. Words are compared case-folded, letters and digits only, so
punctuation, quotes, dashes and layout don't count, but missing, extra or
changed words and numbers do. Running headers, page numbers and the source's
"~ N ~" footers are ignored. Tables can show up as differences when the book
puts their cells in a different reading order.

Run it through scripts/proof.sh, which builds the book first.
"""

import argparse
import difflib
import re
import subprocess
import sys


def pages(pdf, first=None, last=None):
    args = ["pdftotext", "-layout"]
    if first:
        args += ["-f", str(first), "-l", str(last)]
    out = subprocess.run(args + [pdf, "-"], capture_output=True, text=True, check=True).stdout
    return out.split("\f")[:-1] if out.endswith("\f") else out.split("\f")


def words(text):
    text = text.casefold().replace("’", "'").replace("‘", "'")
    return re.findall(r"[0-9a-zÀ-ɏ∞½¼¾]+", text)


def strip_source(page):
    return re.sub(r"~\s*\d+\s*~", " ", page)


def strip_book(page, title):
    lines = [l for l in page.splitlines() if l.strip()]
    if lines and lines[0].strip() == title:
        lines = lines[1:]
    if lines and re.fullmatch(r"\s*\d+\s*", lines[-1]):
        lines = lines[:-1]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book_pdf")
    ap.add_argument("source_pdf")
    ap.add_argument("pages", help="source PDF pages, FIRST-LAST or N")
    ap.add_argument("--title", default="", help="the book's running header, to ignore")
    ap.add_argument("--context", type=int, default=4, help="words of context per difference")
    ap.add_argument("--max", type=int, default=80, help="most differences to print")
    ap.add_argument("--window", type=int, default=60, help="how far (in words) a moved word may go")
    a = ap.parse_args()

    first, _, last = a.pages.partition("-")
    first, last = int(first), int(last or first)

    # Source words, each tagged with its PDF page.
    src, src_page = [], []
    for n, page in enumerate(pages(a.source_pdf, first, last), start=first):
        w = words(strip_source(page))
        src += w
        src_page += [n] * len(w)

    # The book's words, skipping the cover (page 1).
    book = []
    for page in pages(a.book_pdf)[1:]:
        book += words(strip_book(page, a.title))

    if not src:
        sys.exit(f"No text on source pages {a.pages}")

    # Find where the source pages went: the span of the book covered by long
    # matches (short ones also hit the contents and index).
    sm = difflib.SequenceMatcher(None, src, book, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size >= 6]
    if not blocks:
        print(f"Source pages {a.pages} aren't in the book yet ({len(src)} words).")
        return 1
    start = max(0, min(b.b for b in blocks) - (min(b.a for b in blocks)))
    end = min(len(book), max(b.b + b.size for b in blocks) + (len(src) - max(b.a + b.size for b in blocks)))
    span = book[start:end]

    sm = difflib.SequenceMatcher(None, src, span, autojunk=False)
    diffs = [op for op in sm.get_opcodes() if op[0] != "equal"]
    matched = sum(b.size for b in sm.get_matching_blocks())
    # A word that is only moved (a table read in another order) shows up as
    # removed in one place and added nearby: cancel those pairs, so what is
    # left is words that are missing, extra or changed.
    hunks = [[i1, i2, list(src[i1:i2]), list(span[j1:j2])] for _, i1, i2, j1, j2 in diffs]
    for h in hunks:
        for other in hunks:
            if abs(other[0] - h[0]) > a.window:
                continue
            for w in list(h[2]):
                if w in other[3]:
                    h[2].remove(w)
                    other[3].remove(w)
    hunks = [h for h in hunks if h[2] or h[3]]

    print(f"Source pages {a.pages}: {len(src)} words, {matched} matched "
          f"({100 * matched // len(src)}%), {len(hunks)} differences "
          f"({len(diffs) - len(hunks)} more were moved words).")
    c = a.context
    for i1, i2, removed, added in hunks[: a.max]:
        before = " ".join(src[max(0, i1 - c):i1])
        after = " ".join(src[i2:i2 + c])
        removed = f"[-{' '.join(removed)}-] " if removed else ""
        added = f"{{+{' '.join(added)}+}} " if added else ""
        page = src_page[min(i1, len(src) - 1)]
        print(f"p.{page}  ...{before} {removed}{added}{after}...".replace("  ", " "))
    if len(hunks) > a.max:
        print(f"... and {len(hunks) - a.max} more (--max).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
