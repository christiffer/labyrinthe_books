"""Drafts and filing (docs/architecture/contributing.md, MCP tools and Filing).

A draft is a suggestion or problem report written up as a request, kept in
memory for an hour and bound to the account that drafted it: a lost draft is
drafted again. Sending it, from the chat (once the contributor agreed through
elicitation) or from the confirm page, goes through `Filer.file`:

1. the account still exists, isn't suspended, has a name and has agreed the
   current terms; the draft passed its checks;
2. the request is written (`requests.render`) with the name chosen now as
   its credit (product credit 1);
3. `accounts.reserve` checks the limits and counts it, in one transaction;
4. the GitHub App files the issue: `accounts.filed` records it, and the draft
   goes. If GitHub refuses or is down, `accounts.release` gives the place
   back, nothing is counted, and the draft stays to be sent again.

Each try is counted in `chat_requests_filed_total{kind, outcome}`. No
request text is logged.
"""

from __future__ import annotations

import difflib
import logging
import secrets
import time
from dataclasses import dataclass, field, replace

from .. import metrics
from .. import requests as rq
from ..checks import Draft as CheckedDraft
from ..checks import Editable
from . import accounts
from .accounts import Account, Limits
from .db import Database
from .github import GitHubApp, GitHubError

log = logging.getLogger("labyrinthe_chat.contribute")

DRAFT_TTL = 60 * 60
MAX_DRAFTS_PER_ACCOUNT = 20
MAX_DRAFTS = 5000

# The metric's kind of each request kind.
KIND = {rq.SUGGESTION: "suggestion", rq.PROBLEM: "problem"}


@dataclass
class Draft:
    id: str
    account_id: int
    request: rq.Request  # its credit is filled in when it is filed
    summary: str  # what the contributor is shown and agrees to: the diff, or the report
    errors: list[str] = field(default_factory=list)  # the checks' errors: it can't be sent
    created_at: float = field(default_factory=time.time)
    sending: bool = False  # being filed right now

    @property
    def kind(self) -> str:
        return KIND[self.request.kind]

    @property
    def ok(self) -> bool:
        return not self.errors

    @property
    def expires_at(self) -> float:
        return self.created_at + DRAFT_TTL


class Drafts:
    """The drafts in memory, an hour each. Each account keeps its 20 latest,
    and the server 5,000, so that drafting can't fill the memory."""

    def __init__(self, ttl: int = DRAFT_TTL) -> None:
        self.ttl = ttl
        self.items: dict[str, Draft] = {}

    def _prune(self) -> None:
        now = time.time()
        for k in [k for k, d in self.items.items() if now - d.created_at >= self.ttl]:
            del self.items[k]

    def add(self, account_id: int, request: rq.Request, summary: str, errors: list[str]) -> Draft:
        self._prune()
        mine = sorted((d for d in self.items.values() if d.account_id == account_id), key=lambda d: d.created_at)
        for old in mine[: max(0, len(mine) - MAX_DRAFTS_PER_ACCOUNT + 1)]:
            del self.items[old.id]
        while len(self.items) >= MAX_DRAFTS:
            del self.items[min(self.items.values(), key=lambda d: d.created_at).id]
        draft = Draft(secrets.token_urlsafe(16), account_id, request, summary, errors)
        self.items[draft.id] = draft
        return draft

    def get(self, draft_id: str, account_id: int) -> Draft | None:
        """The account's draft, or None: unknown, expired or someone else's
        (which looks the same as unknown)."""
        self._prune()
        d = self.items.get(draft_id) if isinstance(draft_id, str) else None
        return d if d is not None and d.account_id == account_id else None

    def drop(self, draft_id: str) -> None:
        self.items.pop(draft_id, None)


# --- writing drafts up ----------------------------------------------------------------


def markdown_field(section: str | None, n: int) -> str:
    """A Markdown part's `field` in a request, as the source map names it: its
    section's key (its heading's id or slug), `key~n` for the nth section of
    that key in the file, or "" for the text before the first heading."""
    key = section or ""
    return f"{key}~{n}" if n > 1 else key


def changes_of(editable: Editable, checked: CheckedDraft) -> list[rq.Change]:
    """The request's changes, one per changed field or Markdown section, with
    a renamed heading's wording before and after. A data field's before and
    after already hold a heading renamed inside it; a Markdown section's are
    its body."""
    parts = {p.index: p for p in editable.parts}
    out = []
    for ch in checked.changes:
        p = parts[ch.part]
        field = p.field if p.field is not None else markdown_field(p.section, p.n)
        renamed = ch.heading_after is not None
        out.append(
            rq.Change(
                p.file,
                field,
                ch.before,
                ch.after,
                (ch.heading_before or "") if renamed else None,
                ch.heading_after if renamed else None,
            )
        )
    return out


def diff_text(before: str, after: str) -> list[str]:
    """A part's change as diff lines ("- " removed, "+ " added, "  " around
    them), without the file headers."""
    lines = list(difflib.unified_diff(before.split("\n"), after.split("\n"), lineterm="", n=1))
    return [f"{ln[0]} {ln[1:]}".rstrip() for ln in lines[2:] if not ln.startswith("@@")] if lines else []


def suggestion_summary(request: rq.Request, checked: CheckedDraft, editable: Editable) -> str:
    labels = {p.index: p.label for p in editable.parts}
    lines = [f"Suggested change to “{request.entry_title}” ({request.book_title}), edition {request.edition}:", ""]
    for ch in checked.changes:
        lines.append(f"{labels.get(ch.part, ch.label)}:")
        if ch.heading_after is not None:
            lines.append(f"  heading: “{ch.heading_before}” → “{ch.heading_after}”")
        if ch.after != ch.before:
            lines += [f"  {ln}" for ln in diff_text(ch.before, ch.after)]
        lines.append("")
    if checked.warnings:
        lines.append("Pointed out (this goes with the suggestion):")
        lines += [f"- {w.message}" for w in checked.warnings]
        lines.append("")
    if checked.errors:
        lines.append("Errors (it can't be sent until they are fixed):")
        lines += [f"- {e.message}" for e in checked.errors]
        lines.append("")
    if request.note:
        lines += ["Why:", request.note, ""]
    lines.append(f"Credited to the name on your account. The rules committee sees it on GitHub, publicly.")
    return "\n".join(lines).strip()


def report_summary(request: rq.Request) -> str:
    return "\n".join(
        [
            f"Problem report on “{request.entry_title}” ({request.book_title}), edition {request.edition}:",
            "",
            request.note,
            "",
            "Credited to the name on your account. The rules committee sees it on GitHub, publicly.",
        ]
    )


# --- filing -----------------------------------------------------------------------------


@dataclass
class Filed:
    """What became of a try at filing: `outcome` is the metric's, `message`
    what the contributor is told."""

    outcome: str
    message: str
    url: str | None = None
    number: int | None = None

    @property
    def ok(self) -> bool:
        return self.outcome == "ok"


def when(at: int | None) -> str:
    return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(at)) if at is not None else ""


class Filer:
    def __init__(
        self,
        db: Database,
        drafts: Drafts,
        github: GitHubApp | None,
        terms_version: str,
        limits: Limits,
        accepting: bool,
        account_url: str,
    ) -> None:
        self.db = db
        self.drafts = drafts
        self.github = github
        self.terms_version = terms_version
        self.limits = limits
        self.accepting = accepting
        self.account_url = account_url

    def refused(self, draft: Draft, outcome: str, message: str) -> Filed:
        metrics.record_filing(draft.kind, outcome)
        return Filed(outcome, message)

    def not_agreed(self, draft: Draft) -> Filed:
        return self.refused(draft, "not_agreed", "Not sent: you didn't agree to send it. The draft is kept for an hour if you change your mind.")

    def precheck(self, account: Account | None, draft: Draft) -> tuple[str, str] | None:
        """Why the draft can't be sent now, as (outcome, message), or None.
        Asked before the contributor is asked to agree, so that they aren't
        asked for something that would be refused; counts nothing."""
        if account is None:
            return "not_ready", "This account has been closed."
        if account.suspended:
            return "suspended", f"This account is suspended: {account.suspended_reason}"
        if not draft.ok:
            return "checks_failed", "This draft failed its checks, so it can't be sent. Fix it and draft it again:\n- " + "\n- ".join(draft.errors)
        if not self.accepting:
            return "not_ready", "Contributing isn't open yet: the contribution terms are still a draft."
        missing = account.missing(self.terms_version)
        if missing:
            what = " and ".join({"name": "choose the name you are credited by", "terms": "agree the current contribution terms"}[m] for m in missing)
            return "not_ready", f"Before sending, {what} on your account page: {self.account_url}"
        check = accounts.can_send(self.db, account, self.limits)
        if not check.allowed:
            return "limited", f"{check.reason} You can send again from {when(check.next_at)}. Your draft is kept for an hour."
        if self.github is None:
            return "github_error", "Filing isn't set up on this server yet. Your draft is kept for an hour."
        return None

    async def file(self, account_id: int, draft: Draft) -> Filed:
        account = accounts.get(self.db, account_id)
        problem = self.precheck(account, draft)
        if problem is not None:
            return self.refused(draft, *problem)
        if draft.sending:
            # Sent from the chat and from the confirm page at once: filed once.
            return Filed("not_ready", "This draft is being sent already.")

        request = replace(draft.request, credit=account.name)
        try:
            title, body, labels = rq.render(request)
        except rq.RequestError as e:
            return self.refused(draft, "checks_failed", f"This can't be filed as it is: {e}. Change it and draft it again.")

        sent_id, check = accounts.reserve(
            self.db, account, "suggestion" if request.kind == rq.SUGGESTION else "problem", self.terms_version, self.limits, self.accepting
        )
        if sent_id is None:
            if check.next_at is not None:
                return self.refused(draft, "limited", f"{check.reason} You can send again from {when(check.next_at)}. Your draft is kept for an hour.")
            current = accounts.get(self.db, account.id)
            outcome = "suspended" if current is not None and current.suspended else "not_ready"
            return self.refused(draft, outcome, check.reason or "This can't be sent now.")

        # Nothing awaits between the check above and here, so one send wins.
        draft.sending = True
        try:
            issue = await self.github.create_issue(title, body, labels)
        except GitHubError as e:
            accounts.release(self.db, sent_id)
            log.warning("filing failed: %s", e)
            return self.refused(
                draft, "github_error", f"GitHub couldn't take it just now ({e}) Nothing was sent or counted; your draft is kept for an hour, so you can send it again."
            )
        finally:
            draft.sending = False
        accounts.filed(self.db, sent_id, issue.number)
        self.drafts.drop(draft.id)
        metrics.record_filing(draft.kind, "ok")
        log.info("account %d filed issue %d", account.id, issue.number)
        what = "suggestion" if request.kind == rq.SUGGESTION else "report"
        return Filed("ok", f"Sent. Your {what} is filed for the rules committee: {issue.url}", issue.url, issue.number)
