"""The contributor's MCP tools on /contribute/mcp (docs/architecture/contributing.md,
MCP tools): the reading tools, plus `editable_parts`, `draft_suggestion`,
`send_suggestion`, `draft_report`, `send_report` and `my_account`.

Every call carries an access token for an account (oauth.py); the tools act
for that account. A suspended account can read, list its parts and see its
account; drafting and sending refuse with the reason.

Nothing is sent without the contributor's agreement (product in_chat 1, 3),
asked by the server itself, never by the assistant:

- where the client can ask its user (MCP elicitation: on protocol 2026-07-28
  in the call's input-required round trip, or over a connection that can
  send requests mid-call), `send_*` shows the draft and asks yes or no; only
  yes files it;
- otherwise `send_*` files nothing and returns a confirm link, which shows the
  same draft in the browser (signed in, the same account, an hour) and files
  it when the contributor confirms there (web.py).

The answer to an elicitation comes from the client itself, so it is trusted
only from a client whose redirect URIs are all on TRUSTED_CLIENT_HOSTS
(oauth.client_trusted): anyone can register a client named "Claude" and
send a contributor its sign-in link. Every other client gets the confirm
link, which needs the contributor's own browser session.

No `from __future__ import annotations` here: the SDK reads the resolver in
`send_*`'s signature at run time, and it is a local name.
"""

import logging
import time
from collections.abc import Callable
from typing import Annotated, Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.elicitation import AcceptedElicitation, ElicitationResult
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.context import Context
from mcp.server.mcpserver.resolve import Elicit, Resolve
from mcp_types import CallToolResult, ToolAnnotations
from mcp_types.version import is_version_at_least
from pydantic import BaseModel, Field

from .. import requests as rq
from ..checks import Checker, SourceError, UnknownTarget
from ..index import Entry, RulesIndex
from ..server import MAX_REF, READ_ONLY, error_result, located, quoted, text_result
from . import accounts
from .accounts import Account
from .filing import Draft, Drafts, Filer, changes_of, report_summary, suggestion_summary

MAX_TEXT = 60_000
MAX_CHANGES = 50
MAX_HEADING = 200
MAX_DRAFT_ID = 64
MAX_LISTED = 50

log = logging.getLogger("labyrinthe_chat.contribute")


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

DRAFTING = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
SENDING = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)

INSTRUCTIONS = """\
Contributing: this connection is signed in as a contributor, who can suggest \
changes to the books' wording and report problems to the rules committee.

- Change only the passages the contributor asks about, and only as they ask. \
Read the entry, then call `editable_parts` to see its parts and their current \
wording, and give `draft_suggestion` the whole new wording of each part you change.
- Show the contributor the draft exactly as `draft_suggestion` or `draft_report` \
returns it (the diff, the warnings, the errors) and ask them whether to send it. \
Call `send_suggestion` or `send_report` only once they have said yes. The server \
asks them again itself, or gives a link where they confirm it: you can't agree for them.
- A suggestion with errors can't be sent: fix what the errors say and draft again. \
Warnings go with the suggestion.
- For a passage whose words can't be changed here, or when no wording is \
proposed, draft a problem report instead.
- Check the glossary before calling a term a mistake."""


class PartChange(BaseModel):
    part: Annotated[
        int | str,
        Field(description="The part to change: its number, id or label, from editable_parts."),
    ]
    text: Annotated[
        str | None,
        Field(max_length=MAX_TEXT, description="The part's whole new wording, as Markdown (words, bold and italics). Leave it out to rename the heading only."),
    ] = None
    heading: Annotated[
        str | None,
        Field(max_length=MAX_HEADING, description="A new heading, for a part whose heading editable_parts says can be renamed."),
    ] = None


class Agreement(BaseModel):
    send: bool = Field(title="Send it", description="Yes: send it to the rules committee, credited to your name.")


def can_elicit(ctx: Context) -> bool:
    """Whether the client can ask its user a question during this call: it
    declared form elicitation, and either the protocol carries the question
    in the call's round trip (2026-07-28) or the connection can send requests
    mid-call (not a stateless one on an older protocol)."""
    caps = ctx.client_capabilities
    el = caps.elicitation if caps is not None else None
    if el is None or (el.form is None and el.url is not None):
        return False
    version = ctx.protocol_version
    if version is not None and is_version_at_least(version, "2026-07-28"):
        return True
    try:
        return bool(ctx.session.can_send_request)
    except (AttributeError, RuntimeError):
        return False


def add_tools(
    mcp: MCPServer,
    index: RulesIndex,
    checker: Checker,
    db,
    drafts: Drafts,
    filer: Filer,
    public_url: str,
    issues_url: str,
    limits: accounts.Limits,
    trusted_client: Callable[[str], bool] = lambda client_id: False,
) -> None:
    """`trusted_client(client_id)`: whether that client's in-chat agreement is
    trusted (oauth.client_trusted); without it, every send gets a link."""
    account_url = f"{public_url}/contribute/account"

    def current() -> Account | None:
        token = get_access_token()
        if token is None or not (token.subject or "").isdigit():
            return None
        return accounts.get(db, int(token.subject))

    def no_account() -> CallToolResult:
        return error_result(f"This connection's account has been closed. Sign in again at {account_url} and reconnect.")

    def suspended(a: Account) -> CallToolResult:
        return error_result(f"This account is suspended: {a.suspended_reason} It can still read the books, but not suggest or report.")

    def find(ref: str) -> Entry | CallToolResult:
        e = index.resolve(ref)
        if e is not None:
            return e
        same = index.same_title(ref)
        if len(same) > 1:
            lines = [f"Several entries are called \"{same[0].title}\": use the ref of the one you mean.", ""]
            lines += [f"- `{x.ref}` ({located(x, index)})" for x in same]
            return error_result("\n".join(lines))
        near = index.closest(ref)
        lines = [f"No entry {quoted(ref)}. Find it with search, and use the ref it gives."]
        if near:
            lines += ["The closest are:", ""] + [f"- **{x.title}** (`{x.ref}`, {located(x, index)})" for x in near]
        return error_result("\n".join(lines))

    def book_title(book: str) -> str:
        return next((b["title"] for b in index.books if b["book"] == book), book)

    def request_for(kind: str, e: Entry, note: str, books: set[str], changes=(), warnings=(), also=()) -> rq.Request:
        return rq.Request(
            kind=kind,
            ref=e.ref,
            entry_title=e.title,
            book_title=book_title(e.book),
            url=e.url,
            edition=index.edition,
            commit=index.manifest.get("commit") or "",
            source="chat",
            note=note,
            warnings=list(warnings),
            changes=list(changes),
            books=sorted(books - {e.book}),
            also=[rq.Passage(x.ref, x.title, book_title(x.book), x.url) for x in also],
        )

    def still_to_do(a: Account) -> str:
        missing = a.missing(filer.terms_version)
        if not missing:
            return ""
        what = " and ".join({"name": "choose the name they are credited by", "terms": "agree the contribution terms"}[m] for m in missing)
        return f"\n\nBefore it can be sent, the contributor must {what} on their account page: {account_url}"

    def draft_result(a: Account, d: Draft, structured: dict) -> CallToolResult:
        if d.ok:
            tail = (
                f"\n\nDraft `{d.id}`, kept for an hour. Show the contributor the draft above exactly as it is and ask "
                f"whether to send it; once they say yes, call `send_{'suggestion' if d.kind == 'suggestion' else 'report'}` "
                "with this draft_id."
            )
        else:
            tail = "\n\nThis draft can't be sent: fix what the errors say and draft it again."
        return text_result(d.summary + tail + still_to_do(a), {"draft_id": d.id, "ok": d.ok, "expires_at": int(d.expires_at), **structured})

    # --- the source map ---

    @mcp.tool(annotations=READ_ONLY)
    def editable_parts(
        ref: Annotated[str, Field(max_length=MAX_REF, description="The entry's ref from search (`wizards-grimoire:teleport`), or its exact title.")],
    ) -> CallToolResult:
        """The parts of an entry whose wording a suggestion can change, each
        with its number, label and current wording as Markdown, and whether
        its heading can be renamed. An entry set into a book's layout can't
        be changed here: report a problem instead."""
        e = find(ref)
        if isinstance(e, CallToolResult):
            return e
        try:
            ed = checker.editable_parts(e.ref)
        except UnknownTarget:
            return error_result(f"The wording of **{e.title}** (`{e.ref}`) can't be suggested from here. Report a problem instead, with draft_report.")
        except SourceError as err:
            return error_result(f"The sources of **{e.title}** couldn't be read ({err}). Report a problem instead, with draft_report.")
        head = f"# {ed.title} (`{ed.ref}`), {book_title(ed.book)}, edition {index.edition}"
        if ed.layout or not ed.parts:
            text = (
                f"{head}\n\nIts words are set into the layout of the book, not kept as text, so a suggestion can't "
                "change them. Report a problem instead (draft_report), saying what should change."
            )
            return text_result(text, ed.to_dict())
        lines = [head, ""]
        if len(ed.books) > 1:
            lines += [f"Printed in: {', '.join(book_title(b) for b in ed.books)}.", ""]
        for p in ed.parts:
            notes = []
            if p.number:
                notes.append("a whole number" if p.number == "int" else "a number")
            if p.renameable and p.heading:
                notes.append(f"its heading “{p.heading}” can be renamed (`heading`)")
            if p.keep:
                notes.append("keep its include lines as they are")
            extra = f" ({'; '.join(notes)})" if notes else ""
            fence = "````" if "```" in p.text else "```"
            lines += [f"## {p.index}. {p.label}{extra}", f"id: `{p.id}`", fence + "markdown", p.text, fence, ""]
        return text_result("\n".join(lines).strip(), ed.to_dict())

    # --- suggestions ---

    @mcp.tool(annotations=DRAFTING)
    def draft_suggestion(
        ref: Annotated[str, Field(max_length=MAX_REF, description="The entry's ref, as editable_parts took it.")],
        changes: Annotated[
            list[PartChange],
            Field(min_length=1, max_length=MAX_CHANGES, description="Each part to change, with its whole new wording."),
        ],
        note: Annotated[
            str | None,
            Field(max_length=rq.MAX_NOTE, description="Why, in the contributor's words (optional)."),
        ] = None,
    ) -> CallToolResult:
        """Draft a suggested change: applies the new wording to this edition's
        sources, runs the checks, and returns the diff, the warnings and
        errors, and a draft_id. Sends nothing."""
        a = current()
        if a is None:
            return no_account()
        if a.suspended:
            return suspended(a)
        e = find(ref)
        if isinstance(e, CallToolResult):
            return e
        try:
            ed = checker.editable_parts(e.ref)
            checked = checker.apply(e.ref, [c.model_dump() for c in changes])
        except UnknownTarget:
            return error_result(f"The wording of **{e.title}** can't be suggested from here. Report a problem instead, with draft_report.")
        except SourceError as err:
            return error_result(f"The sources of **{e.title}** couldn't be read ({err}). Report a problem instead, with draft_report.")
        parts = {p.index: p for p in ed.parts}
        books = {b for ch in checked.changes for b in parts[ch.part].books} | {e.book}
        request = request_for(
            rq.SUGGESTION, e, (note or "").strip(), books, changes_of(ed, checked) if checked.ok else [], [w.message for w in checked.warnings]
        )
        errors = [x.message for x in checked.errors]
        if not errors:
            try:
                rq.validate(rq.Request(**{**request.__dict__, "credit": "-"}))
            except rq.RequestError as err:
                errors.append(plain_error(err))
        d = drafts.add(a.id, request, suggestion_summary(request, checked, ed), errors)
        if errors and not checked.errors:
            d.summary += "\n\nErrors (it can't be sent until they are fixed):\n- " + "\n- ".join(errors)
        structured = {
            "ref": e.ref,
            "changes": [c.__dict__ for c in checked.changes],
            "warnings": [w.message for w in checked.warnings],
            "errors": errors,
            "diff": checked.diff(),
        }
        return draft_result(a, d, structured)

    # --- reports ---

    @mcp.tool(annotations=DRAFTING)
    def draft_report(
        ref: Annotated[
            str,
            Field(max_length=MAX_REF, description="The entry the problem is in, or the nearest one for something missing or two books that disagree."),
        ],
        description: Annotated[
            str,
            Field(min_length=1, max_length=rq.MAX_NOTE, description="What is wrong, in the contributor's words."),
        ],
        also: Annotated[
            list[Annotated[str, Field(max_length=MAX_REF)]] | None,
            Field(
                max_length=rq.MAX_ALSO,
                description="More passages the problem is about, by ref: for two books that disagree, the other book's passage.",
            ),
        ] = None,
    ) -> CallToolResult:
        """Draft a problem report on a passage (and any others it is about),
        without proposing new wording: returns it with a draft_id. Sends
        nothing."""
        a = current()
        if a is None:
            return no_account()
        if a.suspended:
            return suspended(a)
        e = find(ref)
        if isinstance(e, CallToolResult):
            return e
        others: list[Entry] = []
        for r in also or []:
            x = find(r)
            if isinstance(x, CallToolResult):
                return x
            if x.ref != e.ref and all(x.ref != o.ref for o in others):
                others.append(x)
        text = description.strip()
        if not text:
            return error_result("Say what is wrong: the description is empty.")
        books: set[str] = set()
        for x in (e, *others):
            books |= {x.book, *x.also_in}
            try:
                books |= set(checker.editable_parts(x.ref).books)
            except (UnknownTarget, SourceError):
                pass
        request = request_for(rq.PROBLEM, e, text, books, also=others)
        try:
            rq.validate(rq.Request(**{**request.__dict__, "credit": "-"}))
        except rq.RequestError as err:
            return error_result(plain_error(err))
        d = drafts.add(a.id, request, report_summary(request), [])
        return draft_result(a, d, {"ref": e.ref, "also": [x.ref for x in others], "description": text})

    # --- sending ---

    async def ask_agreement(draft_id: str, ctx: Context) -> Elicit[Agreement] | None:
        """The question the server asks the contributor itself: the draft, and
        yes or no. None when it can't be asked in the chat, or the client's
        answer isn't trusted (then send_* gives a confirm link), or there is
        nothing to ask (send_* refuses)."""
        a = current()
        d = drafts.get(draft_id, a.id) if a is not None else None
        if a is None or d is None or filer.precheck(a, d) is not None or not can_elicit(ctx):
            return None
        token = get_access_token()
        if token is None or not trusted_client(token.client_id):
            return None
        return Elicit(f"Send this to the Labyrinthe rules committee, credited to {a.name}?\n\n{d.summary}", Agreement)

    async def send(kind: str, draft_id: str, agreement: Any) -> CallToolResult:
        a = current()
        if a is None:
            return no_account()
        d = drafts.get(draft_id, a.id)
        if d is None:
            return error_result(f"There is no draft {quoted(draft_id)} for this account: drafts are kept for an hour. Draft it again.")
        if d.kind != kind:
            other = "send_report" if d.kind == "problem" else "send_suggestion"
            return error_result(f"Draft `{d.id}` is a {'problem report' if d.kind == 'problem' else 'suggestion'}: send it with {other}.")
        problem = filer.precheck(a, d)
        if problem is not None:
            return error_result(filer.refused(d, *problem).message)
        if isinstance(agreement, AcceptedElicitation) and agreement.data is None:
            # The client can't ask: the contributor confirms in the browser.
            link = f"{public_url}/contribute/confirm/{d.id}"
            return text_result(
                "Nothing is sent yet. Give the contributor this link: it shows them the same draft, and sends it "
                f"when they confirm it there (signed in as themselves, within the hour):\n\n{link}",
                {"sent": False, "confirm_url": link, "draft_id": d.id, "expires_at": int(d.expires_at)},
            )
        agreed = isinstance(agreement, AcceptedElicitation) and isinstance(agreement.data, Agreement) and agreement.data.send
        if not agreed:
            return text_result(filer.not_agreed(d).message, {"sent": False, "draft_id": d.id})
        filed = await filer.file(a.id, d)
        if not filed.ok:
            return error_result(filed.message)
        return text_result(filed.message, {"sent": True, "url": filed.url, "issue": filed.number})

    @mcp.tool(annotations=SENDING)
    async def send_suggestion(
        draft_id: Annotated[str, Field(max_length=MAX_DRAFT_ID, description="The draft_id draft_suggestion gave.")],
        agreement: Annotated[ElicitationResult[Agreement], Resolve(ask_agreement)],
    ) -> CallToolResult:
        """Send a drafted suggestion to the rules committee, once the
        contributor has seen it and said yes. The server asks them itself, or
        returns a link where they confirm it; then it files the suggestion and
        returns its link. Refused if the draft failed its checks."""
        return await send("suggestion", draft_id, agreement)

    @mcp.tool(annotations=SENDING)
    async def send_report(
        draft_id: Annotated[str, Field(max_length=MAX_DRAFT_ID, description="The draft_id draft_report gave.")],
        agreement: Annotated[ElicitationResult[Agreement], Resolve(ask_agreement)],
    ) -> CallToolResult:
        """Send a drafted problem report to the rules committee, once the
        contributor has seen it and said yes. The server asks them itself, or
        returns a link where they confirm it; then it files the report and
        returns its link."""
        return await send("problem", draft_id, agreement)

    # --- the account ---

    @mcp.tool(annotations=READ_ONLY)
    def my_account() -> CallToolResult:
        """The contributor's credited name, whether they have agreed the
        current terms, how many suggestions and reports they have sent today
        and may send, and the links of the requests they have sent."""
        a = current()
        if a is None:
            return no_account()
        now = int(time.time())
        today = db.one("SELECT COUNT(*) AS n FROM sent WHERE account_id = ? AND at > ?", (a.id, now - limits.window))["n"]
        new = now - a.created_at < limits.new_for
        cap = min(limits.per_new_account, limits.per_account) if new else limits.per_account
        rows = db.query(
            "SELECT kind, at, issue_number FROM sent WHERE account_id = ? AND issue_number IS NOT NULL ORDER BY at DESC, id DESC LIMIT ?",
            (a.id, MAX_LISTED),
        )
        sent = [{"kind": r["kind"], "at": r["at"], "issue": r["issue_number"], "url": f"{issues_url}/{r['issue_number']}"} for r in rows]
        terms_ok = a.terms_version == filer.terms_version
        lines = [
            f"Credited name: {a.name or '(not chosen yet)'}",
            f"Contribution terms: {'agreed' if terms_ok else 'not agreed (the current version)'}",
        ]
        if a.suspended:
            lines.append(f"Suspended: {a.suspended_reason}")
        lines.append(f"Sent in the last 24 hours: {today} of {cap}" + (" (an account's first week)" if new else ""))
        if sent:
            lines += ["", "Requests sent:"] + [f"- {'Suggestion' if s['kind'] == 'suggestion' else 'Problem report'}: {s['url']}" for s in sent]
        lines += ["", f"Account page (name, terms, closing the account): {account_url}"]
        structured = {
            "name": a.name,
            "terms_agreed": terms_ok,
            "suspended": a.suspended_reason if a.suspended else None,
            "sent_last_day": today,
            "limit": cap,
            "requests": sent,
            "account_url": account_url,
        }
        return text_result("\n".join(lines) + still_to_do(a), structured)
