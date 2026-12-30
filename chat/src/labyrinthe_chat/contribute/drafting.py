"""Drafting suggestions and problem reports, for the contributor's MCP tools
(tools.py) and the suggest page (suggest.py) alike: a draft is checked and
written up as a request the same way wherever it comes from, and sent by
the same `Filer.file`.

`check` runs the checks without keeping anything (the suggest page's
preview as the contributor types); `suggestion` and `report` keep a draft
for an hour (filing.Drafts).

The checks take a while on a long text, so they run in worker threads (the
SDK's for the MCP tools, `anyio.to_thread` on the suggest page), at most
MAX_CHECKS at once: the others wait up to CHECK_WAIT seconds, then are told
the server is busy (`Busy`).
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field

from .. import requests as rq
from ..checks import Checker, Draft as CheckedDraft, Editable, SourceError, UnknownTarget
from ..index import Entry, RulesIndex
from .filing import Draft, Drafts, changes_of, report_summary, suggestion_summary

log = logging.getLogger("labyrinthe_chat.contribute")

MAX_CHECKS = 4
CHECK_WAIT = 20.0
BUSY = "The server is busy checking other suggestions. Try again in a moment."


class Busy(Exception):
    """Every check slot stayed taken for CHECK_WAIT seconds."""


def plain_error(err: rq.RequestError) -> str:
    """A request's validation error in plain words for the contributor; the
    technical one is logged."""
    log.info("a draft isn't a valid request: %s", err)
    text = str(err)
    if "control character" in text:
        return "The text holds an invisible control character or a direction mark. Write it again in plain text."
    if "note is longer" in text or "too big" in text:
        return "It is too long to send. Make it shorter."
    if "isn't valid Unicode" in text:
        return "The text holds a character that can't be sent. Write it again in plain text."
    return "Something in it can't be sent as it is. Write it again in plain text."


@dataclass
class Checked:
    """A suggestion checked: the entry's parts, the checks' result, and every
    error (the checks' and the request's own)."""

    entry: Entry
    editable: Editable
    checked: CheckedDraft
    request: rq.Request
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


class Drafting:
    def __init__(self, index: RulesIndex, checker: Checker, drafts: Drafts) -> None:
        self.index = index
        self.checker = checker
        self.drafts = drafts
        self.slots = threading.BoundedSemaphore(MAX_CHECKS)

    def book_title(self, book: str) -> str:
        return next((b["title"] for b in self.index.books if b["book"] == book), book)

    def request_for(
        self, kind: str, e: Entry, note: str, books: set[str], source: str, changes=(), warnings=(), also=()
    ) -> rq.Request:
        return rq.Request(
            kind=kind,
            ref=e.ref,
            entry_title=e.title,
            book_title=self.book_title(e.book),
            url=e.url,
            edition=self.index.edition,
            commit=self.index.manifest.get("commit") or "",
            source=source,
            note=note,
            warnings=list(warnings),
            changes=list(changes),
            books=sorted(books - {e.book}),
            also=[rq.Passage(x.ref, x.title, self.book_title(x.book), x.url) for x in also],
        )

    def check(self, e: Entry, changes: list[dict], note: str, source: str) -> Checked:
        """Apply the changes to the edition's sources and check them, keeping
        nothing. Raises UnknownTarget or SourceError as `Checker` does, and
        Busy. Blocks: run it in a worker thread."""
        if not self.slots.acquire(timeout=CHECK_WAIT):
            raise Busy()
        try:
            return self._check(e, changes, note, source)
        finally:
            self.slots.release()

    def _check(self, e: Entry, changes: list[dict], note: str, source: str) -> Checked:
        ed = self.checker.editable_parts(e.ref)
        checked = self.checker.apply(e.ref, changes)
        parts = {p.index: p for p in ed.parts}
        books = {b for ch in checked.changes for b in parts[ch.part].books} | {e.book}
        request = self.request_for(
            rq.SUGGESTION,
            e,
            (note or "").strip(),
            books,
            source,
            changes_of(ed, checked) if checked.ok else [],
            [w.message for w in checked.warnings],
        )
        errors = [x.message for x in checked.errors]
        if not errors:
            try:
                rq.validate(rq.Request(**{**request.__dict__, "credit": "-"}))
            except rq.RequestError as err:
                errors.append(plain_error(err))
        return Checked(e, ed, checked, request, errors)

    def suggestion(
        self, account_id: int, e: Entry, changes: list[dict], note: str, source: str, keep_failed: bool = True
    ) -> tuple[Draft | None, Checked]:
        """Check a suggestion and keep it as a draft (sendable only if it
        passed; with `keep_failed` False, None for one that failed). Raises
        UnknownTarget, SourceError or Busy."""
        c = self.check(e, changes, note, source)
        if not c.ok and not keep_failed:
            return None, c
        d = self.drafts.add(account_id, c.request, suggestion_summary(c.request, c.checked, c.editable), c.errors)
        if c.errors and not c.checked.errors:
            d.summary += "\n\nErrors (it can't be sent until they are fixed):\n- " + "\n- ".join(c.errors)
        return d, c

    def report_books(self, entries: list[Entry]) -> set[str]:
        """The books a report on these entries is about: theirs, those that
        print them, and those that print their parts."""
        books: set[str] = set()
        for x in entries:
            books |= {x.book, *x.also_in}
            try:
                books |= set(self.checker.editable_parts(x.ref).books)
            except (UnknownTarget, SourceError):
                pass
        return books

    def report(self, account_id: int, e: Entry, others: list[Entry], description: str, source: str) -> Draft | str:
        """Keep a problem report as a draft, or say in plain words why it
        can't be one."""
        text = description.strip()
        if not text:
            return "Say what is wrong: the description is empty."
        request = self.request_for(rq.PROBLEM, e, text, self.report_books([e, *others]), source, also=others)
        try:
            rq.validate(rq.Request(**{**request.__dict__, "credit": "-"}))
        except rq.RequestError as err:
            return plain_error(err)
        return self.drafts.add(account_id, request, report_summary(request), [])
