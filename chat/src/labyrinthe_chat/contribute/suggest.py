"""The suggest page (docs/architecture/suggest_page.md): the editor the
site's "Suggest an edit" links open, at /contribute/suggest?ref=<book>:<id>&edition=<version>.

- Signed out, it signs in with Google and comes back; a new account
  chooses its name and agrees the terms on the way (web.py).
- It shows the passage's title, book and edition (and, when the link came
  from another edition, asks the contributor to make sure it is the passage
  they meant), then one box per editable part (checks.Checker.editable_parts),
  labelled as the source map labels it, with its heading where it can be
  renamed, a value as a one-line box, and a preview beside each.
- "Check" drafts the suggestion (drafting.Drafting, as the MCP tools do) and
  shows the diff of each part with its preview, what the checks point out
  and their errors in plain words, and, if it can be sent, "Send": the page
  is the agreement (filing.PUBLISHED). Send files that same draft through
  Filer.file, the MCP tools' path, and shows the request's link.
- "Report a problem", for any passage and the only choice for a passage set
  into a book's layout: a description and, optionally, more passages it is
  about (refs or links from the site, one a line). Reviewed, then sent the
  same way.
- One script, /contribute/suggest.js, from this server: Bold and Italic
  buttons, and the previews and checks again as the contributor pauses
  typing (POST /contribute/suggest/preview, which keeps no draft). Without
  it, everything works through the Check button.

The checks and previews take a while on a long text, so each page is built
in a worker thread (`anyio.to_thread`), the checks at most
drafting.MAX_CHECKS at once, shared with the MCP tools. A part that grows by
more than checks.MAX_GROWTH is refused on its length, and neither diffed nor
previewed; a Check that fails keeps no draft.
"""

from __future__ import annotations

import logging
import re
from functools import partial
from html import escape as h
from urllib.parse import unquote, urlencode, urlsplit

import anyio
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import Route

from .. import requests as rq
from ..checks import Editable, Part, SourceError, UnknownTarget, normalise_text, too_long
from ..index import Entry
from .accounts import Account
from .drafting import BUSY, Busy, Checked
from .filing import PUBLISHED, Draft, diff_text
from .preview import render

log = logging.getLogger("labyrinthe_chat.contribute")

SUGGEST = "/contribute/suggest"
# A suggestion's form holds every part's whole wording.
MAX_SUGGEST_FORM = 256 * 1024
MAX_ALSO_LINE = 300
MAX_ALSO_BOX = (rq.MAX_ALSO + 1) * MAX_ALSO_LINE
# An edition as the site names it (vYY.MM.N); anything else in a link is
# called "another edition", never echoed.
# A release tag, or a local build's `git describe` (v26.12.3-14-gf965c28f-dirty,
# scripts/env.sh): letters, digits, dots and hyphens only, never free words.
EDITION = re.compile(r"v?[0-9]{2}\.[0-9]{2}\.[0-9]{1,4}(?:-[0-9]{1,6}-g[0-9a-f]{4,40})?(?:-dirty)?")
OTHER_EDITION = "other"
# Why a passage can only be reported (product what_can_be_changed 4).
LAYOUT = (
    "The words of this passage are set into the layout of the book, not kept as text, "
    "so a suggestion can't change them here. Report the problem instead, and the rules committee will make the change."
)
NO_PARTS = (
    "This passage has no wording of its own that can be changed here. "
    "Report the problem instead, and the rules committee will make the change."
)
UNREADABLE = (
    "This passage's source can't be read just now, so its words can't be changed here. "
    "Report the problem instead, and the rules committee will make the change."
)
TOO_LONG_TO_PREVIEW = '<p class="caption">Too long to preview: see what Check says.</p>'
# A data field holding prose: a box of several lines, whatever its length.
PROSE_KEYS = {"description", "background", "notes", "note", "text", "prerequisite", "summary"}

SCRIPT_CSP = (
    "default-src 'none'; style-src 'self'; script-src 'self'; connect-src 'self'; "
    "form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
)

SCRIPT = r"""// The suggest page's one script (chat/src/labyrinthe_chat/contribute/suggest.py):
// Bold and Italic buttons, and the previews and checks as you pause typing.
// Without it, the Check button does the same.
(() => {
  "use strict";
  const form = document.getElementById("edit");
  if (!form) return;
  const results = document.getElementById("results");

  function wrap(box, mark) {
    const a = box.selectionStart, b = box.selectionEnd;
    const words = box.value.slice(a, b);
    box.setRangeText(mark + words + mark, a, b, "end");
    if (a === b) box.selectionStart = box.selectionEnd = a + mark.length;
    box.focus();
    box.dispatchEvent(new Event("input", { bubbles: true }));
  }

  for (const box of form.querySelectorAll("[data-marks]")) {
    const bar = document.createElement("div");
    bar.className = "marks";
    for (const [name, mark] of [["Bold", "**"], ["Italic", "*"]]) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = name;
      button.setAttribute("aria-label", name + ": " + box.dataset.marks);
      button.addEventListener("click", () => wrap(box, mark));
      bar.append(button);
    }
    box.before(bar);
  }

  let timer = 0, asked = 0;
  async function check() {
    const mine = ++asked;
    try {
      const response = await fetch(form.dataset.preview, {
        method: "POST",
        body: new URLSearchParams(new FormData(form)),
        credentials: "same-origin",
        headers: { Accept: "application/json" },
      });
      if (!response.ok || mine !== asked) return;
      const data = await response.json();
      if (mine !== asked) return;
      for (const [part, html] of Object.entries(data.previews || {})) {
        const preview = document.getElementById("preview-" + part);
        if (preview) preview.innerHTML = html;
      }
      if (results) results.innerHTML = data.results;
    } catch (e) {
      // Offline or refused: the Check button still works.
    }
  }

  form.addEventListener("input", () => {
    // A Send button below shows an older draft than the boxes now hold.
    const send = document.getElementById("send");
    if (send) send.remove();
    clearTimeout(timer);
    timer = setTimeout(check, 800);
  });
})();
"""

STYLE = """
.passage { color: #555; }
.parts { display: grid; gap: 1rem; }
.part { border: 1px solid #ddd; padding: .5rem 1rem 1rem; }
.part > label, .part .label { display: block; font-weight: bold; margin: .25rem 0; }
.part textarea, .note textarea, .report textarea { width: 100%; box-sizing: border-box; font: inherit; }
.part input[type=text] { width: 100%; box-sizing: border-box; }
.part .heading { margin-bottom: .5rem; }
.report summary h2 { display: inline; }
.part input[inputmode] { width: 10rem; }
.marks button { margin: 0 .25rem .25rem 0; }
.preview { border-left: 3px solid #ddd; padding: 0 1rem; font-family: Alegreya, Georgia, serif; }
.preview h2, .preview h3, .preview h4, .preview h5, .preview h6 { font-variant: small-caps; color: #951e12; }
.preview .ref { color: #951e12; text-decoration: underline; }
.preview .shared { color: #666; font-style: italic; }
.caption { color: #666; font-size: .875rem; margin: .5rem 0 0; }
pre.diff { white-space: pre-wrap; border: 1px solid #ddd; padding: .5rem 1rem; background: #fafafa; }
pre.diff .del { background: #fbe9e7; text-decoration: line-through; }
pre.diff .ins { background: #e8f5e9; }
.pointed { border-left-color: #b26a00; background: #fff8e1; }
@media (min-width: 60rem) {
  body:has(.parts) { max-width: 72rem; }
  .part.editable { display: grid; grid-template-columns: 1fr 1fr; gap: 0 1.5rem; }
  .part.editable > * { grid-column: 1; }
  .part.editable > .preview-box { grid-column: 2; grid-row: 1 / span 9; }
}
"""


def notice(text: str, ok: bool = False, cls: str = "") -> str:
    return f'<p class="notice{" ok" if ok else ""}{f" {cls}" if cls else ""}" role="{"status" if ok else "alert"}">{h(text)}</p>'


def bullets(intro: str, items: list[str], cls: str = "", role: str = "status") -> str:
    lis = "".join(f"<li>{h(i)}</li>" for i in items)
    return f'<div class="notice{f" {cls}" if cls else ""}" role="{role}"><p>{h(intro)}</p><ul>{lis}</ul></div>'


def clean_edition(raw: str) -> str:
    """The edition a link names, if it looks like one; OTHER_EDITION for
    anything else, so that a link can't put its own words on the page."""
    raw = raw.strip()
    if not raw:
        return ""
    return raw if EDITION.fullmatch(raw) else OTHER_EDITION


def short(text: str, n: int = 80) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


def is_prose(part: Part) -> bool:
    if part.field is None:
        return True
    last = part.field.rsplit(".", 1)[-1].split("[", 1)[0]
    return last in PROSE_KEYS or "\n" in part.text or len(part.text) > 80


def ref_of(line: str) -> str:
    """A passage named in a report's "also" box: a ref (`book:slug`), a title,
    or a link from the site (`…/<book>/<chapter>.html#<slug>`)."""
    line = line.strip()
    url = urlsplit(line)
    if url.scheme in ("http", "https") and url.fragment:
        segments = [s for s in url.path.split("/") if s]
        if len(segments) >= 2:
            return f"{unquote(segments[-2])}:{unquote(url.fragment)}"
    return line


class SuggestPage:
    """The suggest page's handlers, on the contribute app's shared parts
    (web.Contribute): sessions, CSRF, drafting and the filer."""

    def __init__(self, contribute) -> None:
        self.c = contribute
        self.index = contribute.index

    # --- helpers ---

    def page(self, title: str, body: str, status: int = 200, script: bool = False) -> HTMLResponse:
        from .web import page

        head = f'<link rel="stylesheet" href="{SUGGEST}.css">'
        if script:
            head += f'<script src="{SUGGEST}.js" defer></script>'
        response = page(title, body, status, head=head)
        if script:
            response.headers["Content-Security-Policy"] = SCRIPT_CSP
        return response

    def here(self, ref: str, edition: str = "") -> str:
        query = {"ref": ref, **({"edition": edition} if edition else {})}
        return f"{SUGGEST}?{urlencode(query)}"

    def book_title(self, book: str) -> str:
        return self.c.drafting.book_title(book)

    def missing_passage(self, ref: str) -> Response:
        site = self.index.manifest.get("site_url") or ""
        back = f' <a href="{h(site)}">Find it on the site</a> and follow its "Suggest an edit" link again.' if site else ""
        return self.page(
            "Suggest an edit",
            f'<p class="notice" role="alert">There is no passage “{h(short(ref))}” in edition {h(self.index.edition)} of the books. '
            f"It may have been renamed or moved since the page you came from.{back}</p>",
            404,
        )

    def find(self, ref: str) -> Entry | None:
        return self.index.resolve(ref) if ref and len(ref) <= 300 else None

    def editable(self, e: Entry) -> tuple[Editable | None, str]:
        """The entry's parts, or None and why it can only be reported: set
        into a layout, no parts, or sources that can't be read."""
        try:
            ed = self.c.checker.editable_parts(e.ref)
        except UnknownTarget:
            return None, NO_PARTS
        except SourceError:
            log.warning("the sources of %s couldn't be read", e.ref)
            return None, UNREADABLE
        if ed.layout:
            return None, LAYOUT
        return (ed, "") if ed.parts else (None, NO_PARTS)

    def not_ready(self, account: Account, ref: str, edition: str) -> str | None:
        """What the account still has to do on its account page before it
        can send, as HTML with a link there that comes back; None if
        nothing."""
        missing = account.missing(self.c.config.terms_version)
        if not missing:
            return None
        what = " and ".join(
            {"name": "choose the name you are credited by", "terms": "agree the current contribution terms"}[m] for m in missing
        )
        link = f"/contribute/account?{urlencode({'next': self.here(ref, edition)})}"
        return f'Before you can send, {h(what)} on <a href="{h(link)}">your account page</a>.'

    async def threaded(self, fn, *args, **kwargs) -> Response:
        """Build a page in a worker thread: the checks and previews take a
        while on a long text, and the event loop serves everyone."""
        return await anyio.to_thread.run_sync(partial(fn, *args, **kwargs))

    # --- GET /contribute/suggest ---

    async def suggest_page(self, request: Request) -> Response:
        ref = request.query_params.get("ref", "").strip()
        edition = clean_edition(request.query_params.get("edition", "")[:40])
        account, token = self.c.account_of(request)
        if not ref:
            return self.page(
                "Suggest an edit",
                notice('No passage is named. Open a passage on the site and follow its "Suggest an edit" link.'),
                400,
            )
        if not account:
            return self.c.signin_first(self.here(ref, edition))
        e = self.find(ref)
        if e is None:
            return self.missing_passage(ref)
        return await self.threaded(self.render, account, token, e, edition)

    # --- the page ---

    def render(
        self,
        account: Account,
        token: str,
        e: Entry,
        edition: str,
        values: dict[str, str] | None = None,
        note: str = "",
        results: str = "",
        report: dict | None = None,
        status: int = 200,
    ) -> Response:
        """The editor. `values`: the form as sent (text-<n>, heading-<n>);
        `results`: the Check's; `report`: the report form as sent, with its
        review (`review`) or error (`error`)."""
        csrf = self.c.csrf(token)
        ed, why_not = self.editable(e)
        book = self.book_title(e.book)
        hidden = (
            f'<input type="hidden" name="csrf" value="{h(csrf)}">'
            f'<input type="hidden" name="ref" value="{h(e.ref)}">'
            + (f'<input type="hidden" name="edition" value="{h(edition)}">' if edition else "")
        )
        out = [
            f'<p class="passage"><strong>{h(e.title)}</strong>, {h(book)}, edition {h(self.index.edition)}. '
            f'<a href="{h(e.url)}">Read it on the site</a>.</p>'
        ]
        if edition and edition != self.index.edition:
            came = "another edition" if edition == OTHER_EDITION else f"edition {edition}"
            out.append(
                notice(
                    f"You came from {came} of the books, and this is edition {self.index.edition}. "
                    f"Passages may have changed or moved since: make sure “{e.title}” in {book} is the passage you meant."
                )
            )
        problem = self.c.filer.account_problem(account, drafted=False)
        if problem is not None:
            outcome, message = problem
            if outcome == "suspended":
                out.append(notice(f"{message} It can still read the books, but not suggest or report."))
                return self.page("Suggest an edit", "".join(out), 403)
            todo = self.not_ready(account, e.ref, edition) if outcome == "not_ready" else None
            if todo is not None:
                out.append(f'<p class="notice" role="alert">{todo} You can write and check your suggestion meanwhile.</p>')
            else:
                out.append(notice(f"{message} You can still write and check a suggestion."))

        values = values or {}
        if ed is not None:
            out.append(
                "<p>Change the words below, with bold and italics as you need them (write <code>**bold**</code> and <code>*italic*</code>). "
                "Pointers to other passages, runes and text shared from another book stay as they are. "
                "Press Check to see your change as the site will show it, then send it.</p>"
            )
            boxes = []
            for p in ed.parts:
                boxes.append(self.part_box(p, values))
            out.append(
                f'<form method="post" action="{SUGGEST}/check" id="edit" data-preview="{SUGGEST}/preview">{hidden}'
                f'<div class="parts">{"".join(boxes)}</div>'
                f'<p class="note"><label for="note">Why (optional, shown with your suggestion)</label>'
                f'<textarea id="note" name="note" rows="3" maxlength="{rq.MAX_NOTE}">\n{h(note)}</textarea></p>'
                '<button type="submit">Check</button></form>'
            )
            out.append(f'<div id="results" aria-live="polite">{results}</div>')
        else:
            out.append(notice(why_not))
        out.append(self.report_form(hidden, report, open_=ed is None or report is not None))
        return self.page("Suggest an edit", "".join(out), status, script=ed is not None)

    def part_box(self, p: Part, values: dict[str, str]) -> str:
        text = values.get(f"text-{p.index}", p.text)
        field_id = f"text-{p.index}"
        extra = []
        if p.renameable and p.heading:
            heading = values.get(f"heading-{p.index}", p.heading)
            extra.append(
                f'<p class="heading"><label for="heading-{p.index}">Heading</label>'
                f'<input type="text" id="heading-{p.index}" name="heading-{p.index}" value="{h(heading)}" maxlength="200"></p>'
            )
        if p.number:
            kind, pattern, mode = ("a whole number", r"[\-+]?[0-9]+", "numeric") if p.number == "int" else ("a number", r"[\-+]?([0-9]+\.?[0-9]*|\.[0-9]+)", "decimal")
            control = (
                f'<input type="text" id="{field_id}" name="{field_id}" value="{h(text)}" inputmode="{mode}" '
                f'pattern="{pattern}" aria-describedby="{field_id}-kind" required>'
                f'<span class="caption" id="{field_id}-kind">{kind.capitalize()}.</span>'
            )
            preview = ""
        elif is_prose(p):
            rows = min(20, max(3, text.count("\n") + 2, len(text) // 70 + 2))
            control = (
                f'<textarea id="{field_id}" name="{field_id}" rows="{rows}" data-marks="{h(p.label)}">\n{h(text)}</textarea>'
            )
            preview = TOO_LONG_TO_PREVIEW if too_long(p.text, text) else render(text)
        else:
            control = f'<input type="text" id="{field_id}" name="{field_id}" value="{h(text)}" data-marks="{h(p.label)}">'
            preview = TOO_LONG_TO_PREVIEW if too_long(p.text, text) else render(text)
        if p.keep:
            extra.append('<p class="caption">Keep its shared-text lines (<code>&lt;!-- … --&gt;</code>) as they are.</p>')
        if len(p.books) > 1:
            extra.append(f'<p class="caption">Printed in {h(", ".join(self.book_title(b) for b in p.books))}.</p>')
        preview_box = (
            f'<div class="preview-box"><p class="caption">How it will look</p>'
            f'<div class="preview" id="preview-{p.index}">{preview}</div></div>'
            if not p.number
            else ""
        )
        cls = "part editable" if preview_box else "part"
        return (
            f'<div class="{cls}"><label for="{field_id}">{h(p.label)}</label>{"".join(extra[:1])}{control}'
            f'{"".join(extra[1:])}{preview_box}</div>'
        )

    def report_form(self, hidden: str, report: dict | None, open_: bool) -> str:
        report = report or {}
        parts = [
            f'<details class="report"{" open" if open_ else ""}><summary><h2>Report a problem</h2></summary>',
            "<p>Rather describe what is wrong than change the words? Tell the rules committee here. "
            "It changes nothing in the books: the committee decides how to fix it.</p>",
        ]
        if report.get("error"):
            parts.append(notice(report["error"]))
        parts.append(
            f'<form method="post" action="{SUGGEST}/report">{hidden}'
            f'<p><label for="description">What is wrong</label>'
            f'<textarea id="description" name="description" rows="5" required maxlength="{rq.MAX_NOTE}">\n{h(report.get("description", ""))}</textarea></p>'
            '<p><label for="also">Other passages it is about (optional): for two books that disagree, the other passage. '
            "Paste its link from the site, one a line.</label>"
            f'<textarea id="also" name="also" rows="2" maxlength="{MAX_ALSO_BOX}">\n{h(report.get("also", ""))}</textarea></p>'
            '<button type="submit">Review the report</button></form>'
        )
        if report.get("review"):
            parts.append(report["review"])
        parts.append("</details>")
        return "".join(parts)

    # --- checking a suggestion ---

    def changes_from(self, fields: dict[str, str], e: Entry) -> list[dict]:
        """The form's boxes as changes, for the parts whose words or heading
        differ from the edition's."""
        ed = self.c.checker.editable_parts(e.ref)
        changes = []
        for p in ed.parts:
            text = fields.get(f"text-{p.index}")
            heading = fields.get(f"heading-{p.index}") if p.renameable else None
            change: dict = {"part": p.index}
            if text is not None and normalise_text(text) != normalise_text(p.text):
                change["text"] = text
            if heading is not None and " ".join(heading.split()) != (p.heading or ""):
                change["heading"] = heading
            if len(change) > 1:
                changes.append(change)
        return changes

    def results(self, c: Checked) -> str:
        """What the checks say, and each part's change: the Check's results,
        and the live ones."""
        out = []
        if c.errors:
            out.append(bullets("It can't be sent until this is fixed:", c.errors, role="alert"))
        if c.checked.warnings:
            out.append(
                bullets(
                    "Pointed out (this goes with your suggestion to the rules committee; it doesn't stop it):",
                    [w.message for w in c.checked.warnings],
                    "pointed",
                )
            )
        labels = {p.index: p for p in c.editable.parts}
        if c.checked.changes:
            out.append("<h2>Your change</h2>")
        for ch in c.checked.changes:
            p = labels[ch.part]
            out.append(f"<h3>{h(p.label)}</h3>")
            if ch.heading_after is not None:
                out.append(f"<p>Heading: “{h(ch.heading_before or '')}” becomes “{h(ch.heading_after)}”.</p>")
            if too_long(ch.before, ch.after):
                out.append(f'<p class="caption">It grows by {len(ch.after) - len(ch.before):,} characters: too long to show.</p>')
            elif ch.after != ch.before:
                lines = []
                for ln in diff_text(ch.before, ch.after):
                    cls = {"-": "del", "+": "ins"}.get(ln[:1], "")
                    sr = {"-": "Removed: ", "+": "Added: "}.get(ln[:1], "")
                    text = h(ln[2:])
                    lines.append(f'<span class="{cls}"><span class="visually-hidden">{sr}</span>{text}</span>' if cls else text)
                out.append(f'<pre class="diff">{chr(10).join(lines)}</pre>')
                if not p.number:
                    out.append(f'<p class="caption">How it will look</p><div class="preview">{render(ch.after)}</div>')
        if c.request.note:
            out.append(f'<h3>Why</h3><p class="why">{h(c.request.note)}</p>')
        return "".join(out)

    async def _post(self, request: Request, limit: int = MAX_SUGGEST_FORM):
        account, token = self.c.account_of(request)
        fields = await self.c.checked_form(request, token, limit) if account else None
        return account, token, fields

    def _guard(self, account: Account, fields: dict[str, str]) -> tuple[Entry | None, Response | None]:
        e = self.find(fields.get("ref", "").strip())
        if e is None:
            return None, self.missing_passage(fields.get("ref", ""))
        if account.suspended:
            return None, self.page(
                "Suggest an edit",
                notice(f"This account is suspended: {account.suspended_reason} It can still read the books, but not suggest or report."),
                403,
            )
        return e, None

    async def check(self, request: Request) -> Response:
        account, token, fields = await self._post(request)
        if fields is None:
            return self.c.forbidden()
        e, refused = self._guard(account, fields)
        if refused is not None:
            return refused
        return await self.threaded(self._check, account, token, e, fields)

    def _check(self, account: Account, token: str, e: Entry, fields: dict[str, str]) -> Response:
        edition = clean_edition(fields.get("edition", "")[:40])
        values = {k: v for k, v in fields.items() if k.startswith(("text-", "heading-"))}
        note = fields.get("note", "")
        ed, _ = self.editable(e)
        if ed is None:
            return self.render(account, token, e, edition, report={})
        try:
            # A failed Check keeps no draft: there is nothing to send.
            d, c = self.c.drafting.suggestion(account.id, e, self.changes_from(fields, e), note, "site", keep_failed=False)
        except (UnknownTarget, SourceError):
            return self.render(account, token, e, edition, report={"error": UNREADABLE})
        except Busy:
            return self.render(account, token, e, edition, values=values, note=note, results=notice(BUSY), status=503)
        results = self.results(c) + (self.send_box(account, token, d, "suggestion", edition) if d is not None else "")
        return self.render(account, token, e, edition, values=values, note=note, results=results, status=200 if c.ok else 400)

    async def preview(self, request: Request) -> Response:
        """The live previews and checks, as the contributor types: nothing is
        kept."""
        account, token, fields = await self._post(request)
        if fields is None:
            return JSONResponse({"error": "forbidden"}, status_code=403)
        e, refused = self._guard(account, fields)
        if refused is not None:
            return JSONResponse({"error": "not editable"}, status_code=400)
        return await self.threaded(self._preview, e, fields)

    def _preview(self, e: Entry, fields: dict[str, str]) -> Response:
        ed, _ = self.editable(e)
        if ed is None:
            return JSONResponse({"error": "not editable"}, status_code=400)
        try:
            changes = self.changes_from(fields, e)
            previews = {}
            for p in ed.parts:
                if not p.number:
                    text = fields.get(f"text-{p.index}", p.text)
                    previews[str(p.index)] = TOO_LONG_TO_PREVIEW if too_long(p.text, text) else render(text)
            if not changes:
                return JSONResponse({"previews": previews, "results": ""})
            c = self.c.drafting.check(e, changes, fields.get("note", ""), "site")
        except (UnknownTarget, SourceError):
            return JSONResponse({"error": "not editable"}, status_code=400)
        except Busy:
            return JSONResponse({"error": "busy"}, status_code=503)
        results = self.results(c)
        if c.ok:
            results += '<p class="caption">Press Check to send it.</p>'
        return JSONResponse({"previews": previews, "results": results})

    def send_box(self, account: Account, token: str, d: Draft, what: str, edition: str = "") -> str:
        """Send, under the draft it sends, or why it can't be sent."""
        if not d.ok:
            return ""
        problem = self.c.filer.precheck(account, d)
        if problem is not None:
            todo = self.not_ready(account, d.request.ref, edition) if problem[0] == "not_ready" else None
            if todo is not None:
                return f'<div id="send"><p class="notice" role="alert">{todo} Your draft is kept for an hour.</p></div>'
            return f'<div id="send">{notice(problem[1])}</div>'
        published = PUBLISHED.replace("under your chosen name", f"under your chosen name ({account.name})")
        return (
            f'<div id="send"><p>{h(published)}</p>'
            f'<form method="post" action="{SUGGEST}/send"><input type="hidden" name="csrf" value="{h(self.c.csrf(token))}">'
            f'<input type="hidden" name="draft" value="{h(d.id)}">'
            f'<button type="submit">Send this {what} to the rules committee</button></form></div>'
        )

    # --- reporting a problem ---

    async def report(self, request: Request) -> Response:
        account, token, fields = await self._post(request)
        if fields is None:
            return self.c.forbidden()
        e, refused = self._guard(account, fields)
        if refused is not None:
            return refused
        return await self.threaded(self._report, account, token, e, fields)

    def _report(self, account: Account, token: str, e: Entry, fields: dict[str, str]) -> Response:
        edition = clean_edition(fields.get("edition", "")[:40])
        description, also = fields.get("description", ""), fields.get("also", "")
        form = {"description": description, "also": also}
        others: list[Entry] = []
        lines = [x for x in also.splitlines() if x.strip()]
        if len(lines) > rq.MAX_ALSO + 1:
            # Before resolving any: the box may hold many lines.
            form["error"] = f"A report can be about at most {rq.MAX_ALSO} other passages."
            return self.render(account, token, e, edition, report=form, status=400)
        for line in lines:
            x = self.find(ref_of(line)[:MAX_ALSO_LINE])
            if x is None:
                form["error"] = f"No passage “{line.strip()[:80]}” in this edition. Paste its link from the site, or leave it out."
                return self.render(account, token, e, edition, report=form, status=400)
            if x.ref != e.ref and all(x.ref != o.ref for o in others):
                others.append(x)
        if len(others) > rq.MAX_ALSO:
            form["error"] = f"A report can be about at most {rq.MAX_ALSO} other passages."
            return self.render(account, token, e, edition, report=form, status=400)
        d = self.c.drafting.report(account.id, e, others, description, "site")
        if isinstance(d, str):
            form["error"] = d
            return self.render(account, token, e, edition, report=form, status=400)
        review = ["<h3>Your report</h3>"]
        if others:
            review.append("<p>Also about: " + "; ".join(f"“{h(x.title)}” ({h(self.book_title(x.book))})" for x in others) + "</p>")
        review.append(f'<p class="why">{h(d.request.note)}</p>')
        form["review"] = "".join(review) + self.send_box(account, token, d, "report", edition)
        return self.render(account, token, e, edition, report=form)

    # --- sending ---

    async def send(self, request: Request) -> Response:
        account, token, fields = await self._post(request, 4096)
        if fields is None:
            return self.c.forbidden()
        draft_id = fields.get("draft", "")
        d = self.c._confirm_draft(account, draft_id)
        if d is None:
            return self.page(
                "Nothing to send",
                notice("This draft has expired or was sent already. Drafts are kept for an hour: go back, and check it again."),
                404,
            )
        filed = await self.c.filer.file(account.id, d)
        passage = d.request
        back = self.here(passage.ref)
        if not filed.ok:
            return self.page(
                "Not sent",
                notice(filed.message) + f'<p><a href="{h(back)}">Back to “{h(passage.entry_title)}”</a></p>',
                409 if filed.outcome == "github_error" else 400,
            )
        what = "suggestion" if d.kind == "suggestion" else "report"
        return self.page(
            "Sent",
            notice(f"Your {what} is sent to the rules committee. Thank you.", ok=True)
            + f'<p><a href="{h(filed.url)}">Follow it on the rules committee’s public list</a> (on GitHub): the committee discusses it there, and you are credited by your chosen name.</p>'
            + f'<p><a href="{h(passage.url)}">Back to “{h(passage.entry_title)}” on the site</a></p>',
        )

    # --- assets ---

    async def script(self, _: Request) -> Response:
        return Response(SCRIPT, media_type="text/javascript", headers={"Cache-Control": "public, max-age=3600"})

    async def style(self, _: Request) -> Response:
        return Response(STYLE, media_type="text/css", headers={"Cache-Control": "public, max-age=3600"})

    def routes(self) -> list[Route]:
        return [
            Route(SUGGEST, self.suggest_page, methods=["GET"]),
            Route(f"{SUGGEST}/check", self.check, methods=["POST"]),
            Route(f"{SUGGEST}/preview", self.preview, methods=["POST"]),
            Route(f"{SUGGEST}/report", self.report, methods=["POST"]),
            Route(f"{SUGGEST}/send", self.send, methods=["POST"]),
            Route(f"{SUGGEST}.js", self.script, methods=["GET"]),
            Route(f"{SUGGEST}.css", self.style, methods=["GET"]),
        ]
