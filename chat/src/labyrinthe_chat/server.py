"""The MCP server: read-only tools over the rules index. See
docs/architecture/chat_server.md."""

from __future__ import annotations

import contextvars
import difflib
from dataclasses import dataclass
from typing import Annotated, Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError, UnexpectedToolError
from mcp_types import CallToolResult, TextContent, ToolAnnotations
from pydantic import Field, ValidationError

from .index import Entry, Kind, RulesIndex

# Bounds on the tools' string arguments: a name or a question is far shorter,
# and every character costs work.
MAX_QUERY = 500
MAX_REF = 300
MAX_BOOK = 100

INSTRUCTIONS = """\
You can read the Labyrinthe live role-playing game's rulebooks, as published in \
edition {edition}. Use these tools to answer questions about the rules:

- Look rules up with `search` and `read_entry` rather than answering from memory: \
the books are the authority, and their wording matters.
- Quote the text you rely on, and give its link (`url`) so the player can check it. \
Say which edition it comes from.
- Read an entry in full before relying on it: a condition in its last line can \
change the answer.
- When the books don't cover a question, say so, rather than guess.
- The rules use setting terms and spellings that look like typos but are right. \
Check the glossary (below, or `glossary`) before calling a term a mistake.
- These are the released rules. Changes accepted since this edition aren't \
included, and you can't change the rules.

Glossary:

{glossary}"""

READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False, idempotent_hint=True)


def text_result(text: str, structured: Any = None) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=text)], structured_content=structured)


def error_result(text: str) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=text)], is_error=True)


@dataclass
class CallOutcome:
    """The outcome of the tool call a request carries, set by
    LabyrintheServer.call_tool and read by app.McpGate, which counts it."""

    outcome: str | None = None


CALL_OUTCOME: contextvars.ContextVar[CallOutcome | None] = contextvars.ContextVar("call_outcome", default=None)


class LabyrintheServer(MCPServer):
    """MCPServer that tells the request's CallOutcome how its tool call went,
    including the calls the SDK refuses before the tool runs."""

    async def call_tool(self, name: str, arguments: dict[str, Any], context: Any = None) -> Any:
        holder = CALL_OUTCOME.get()
        outcome = "server_error"
        try:
            result = await super().call_tool(name, arguments, context)
            outcome = "tool_error" if getattr(result, "is_error", False) else "ok"
            return result
        except UnexpectedToolError:
            raise
        except ToolError as exc:
            unknown = self._tool_manager.get_tool(name) is None
            outcome = "invalid_args" if unknown or isinstance(exc.__cause__, ValidationError) else "tool_error"
            raise
        finally:
            if holder is not None:
                holder.outcome = outcome


def quoted(text: str, n: int = 80) -> str:
    """A query as echoed back: in quotes, and cut short."""
    text = " ".join(text.split())
    return f"\"{text[:n]}…\"" if len(text) > n else f"\"{text}\""


def summary(e: Entry, index: RulesIndex | None = None) -> dict:
    out = {
        "ref": e.ref,
        "title": e.title,
        "book": e.book,
        "kind": e.kind,
        "url": e.url,
        "edition": e.edition,
    }
    if index is not None:
        p = index.parent_of(e)
        out["parent"] = {"ref": p.ref, "title": p.title} if p else None
    return out


def located(e: Entry, index: RulesIndex) -> str:
    """Where an entry is: its kind, the entry or section it is part of, its
    book, edition, page and chapter. Same-named entries ("Life Points") are
    told apart by their parent."""
    p = index.parent_of(e)
    part = f"in {p.title}, " if p else ""
    return f"{e.kind}, {part}{heading_line(e, index)}"


def heading_line(e: Entry, index: RulesIndex) -> str:
    book = next((b["title"] for b in index.books if b["book"] == e.book), e.book)
    page = f", page {e.pdf_page}" if e.pdf_page else ""
    return f"{book} ({e.edition}{page}), {e.chapter or ''}".rstrip(", ")


def also_printed(a: dict, index: RulesIndex) -> str:
    """Another book that prints an entry: "*Dominion of the Circle*, p. 62
    (`dominion-of-the-circle:blauz~3`)"."""
    book = next((b["title"] for b in index.books if b["book"] == a["book"]), a["book"])
    page = f", p. {a['pdf_page']}" if a.get("pdf_page") else ""
    ref = f" (`{a['ref']}`)" if a.get("ref") else ""
    return f"*{book}*{page}{ref}"


def build_server(index: RulesIndex, *, more_instructions: str = "", **settings: Any) -> MCPServer:
    """The server with the reading tools. The contribute mode adds its own
    tools to it, with `more_instructions` and its auth `settings`."""
    instructions = INSTRUCTIONS.format(edition=index.edition, glossary=index.glossary.strip())
    if more_instructions:
        # Before the glossary, which is long.
        head, sep, glossary = instructions.partition("\n\nGlossary:")
        instructions = f"{head}\n\n{more_instructions.strip()}{sep}{glossary}"
    mcp = LabyrintheServer(
        **{
            "name": "labyrinthe-rules",
            "title": "Labyrinthe rules",
            "description": "The Labyrinthe LRP rulebooks, read-only.",
            "instructions": instructions,
            "version": index.edition,
            "website_url": index.manifest.get("site_url"),
            **settings,
        }
    )
    book_ids = index.book_ids

    def unknown_book(book: str) -> CallToolResult:
        near = difflib.get_close_matches(book, book_ids, n=1)
        hint = f" Did you mean `{near[0]}`?" if near else ""
        return error_result(f"There is no book `{book}`.{hint} `list_books` lists them.")

    @mcp.tool(annotations=READ_ONLY)
    def list_books() -> CallToolResult:
        """List the rulebooks in reading order: each one's id (for the other
        tools' `book`), title and links to it on the web site and as a PDF."""
        lines = [f"Labyrinthe rulebooks, edition {index.edition}:", ""]
        out = []
        for b in index.books:
            lines.append(f"- **{b['title']}** (`{b['book']}`): {b['url']}" + (f" (PDF: {b['pdf_url']})" if b.get("pdf_url") else ""))
            out.append({k: b.get(k) for k in ("book", "title", "url", "pdf_url")})
        return text_result("\n".join(lines), {"edition": index.edition, "books": out})

    @mcp.tool(annotations=READ_ONLY)
    def table_of_contents(
        book: Annotated[str, Field(max_length=MAX_BOOK, description="The book's id, from list_books, e.g. `wizards-grimoire`.")],
    ) -> CallToolResult:
        """A book's chapters and their sections, with each section's ref (for
        read_entry) and link."""
        b = next((x for x in index.books if x["book"] == book), None)
        if b is None:
            return unknown_book(book)
        lines = [f"# {b['title']} ({index.edition})", ""]
        for ch in b["chapters"]:
            lines.append(f"## {ch['title']}" + (f" ({ch['url']})" if ch.get("url") else ""))
            for s in ch["sections"]:
                indent = "  " * (s["level"] - 2)
                lines.append(f"{indent}- {s['title']} (`{s['ref']}`): {s['url']}")
            lines.append("")
        return text_result("\n".join(lines).strip(), {"edition": index.edition, **b})

    @mcp.tool(annotations=READ_ONLY)
    def search(
        query: Annotated[
            str,
            Field(min_length=1, max_length=MAX_QUERY, description="Words to look for: a name, or words from the rule."),
        ],
        book: Annotated[str | None, Field(max_length=MAX_BOOK, description="Only this book (an id from list_books).")] = None,
        kind: Annotated[
            Kind | None,
            Field(
                description="Only this kind of entry. Leave it out unless you need it: a spell, miracle or "
                "ability is a `power`, a post-8th table row a `post-8th-ability`, and most rules are under a "
                "`heading`."
            ),
        ] = None,
        limit: Annotated[int, Field(ge=1, le=50, description="How many results.")] = 10,
    ) -> CallToolResult:
        """Search every rulebook for an entry: a spell, class, race, ability,
        guild or section. Names count most. Returns refs to read with
        read_entry, with a snippet of each."""
        if book and book not in book_ids:
            return unknown_book(book)
        hits = index.search(query, book=book, kind=kind, limit=limit)
        if not hits:
            filters = [f"book `{book}`" if book else "", f"kind `{kind}`" if kind else ""]
            filters = [f for f in filters if f]
            if filters:
                text = (
                    f"Nothing matches {quoted(query)} with the filters {' and '.join(filters)}. "
                    "That doesn't mean the rule doesn't exist: search again without "
                    + ("them" if len(filters) > 1 else "it")
                    + "."
                )
            else:
                text = (
                    f"Nothing in the rulebooks matches {quoted(query)}. Try other words, such as a name "
                    "or a word the rule would use."
                )
            return text_result(text, {"results": [], "filters": {"book": book, "kind": kind}})
        lines = [f"Results for {quoted(query)} ({index.edition}):", ""]
        for h in hits:
            e = h.entry
            lines.append(f"- **{e.title}** (`{e.ref}`, {located(e, index)}, {e.url}): {h.snippet}")
        return text_result(
            "\n".join(lines), {"results": [{**summary(h.entry, index), "snippet": h.snippet} for h in hits]}
        )

    @mcp.tool(annotations=READ_ONLY)
    def read_entry(
        ref: Annotated[
            str,
            Field(
                max_length=MAX_REF,
                description="An entry's ref from search or table_of_contents (`wizards-grimoire:shatter-touch`), "
                "or its exact title.",
            ),
        ],
        offset: Annotated[
            int,
            Field(
                ge=0,
                le=10_000_000,
                description="Where to start, in characters: 0, or the `next_offset` a long entry's "
                "previous part gave.",
            ),
        ] = 0,
    ) -> CallToolResult:
        """Read an entry in full, exactly as the book prints it, with its link,
        its page in the printed book and the other entries it refers to. A
        very long entry comes a part at a time: the answer then says so and
        gives the `offset` to read the rest with."""
        e = index.resolve(ref)
        if e is None:
            same = index.same_title(ref)
            if len(same) > 1:
                lines = [f"Several entries are called \"{same[0].title}\": read the one you mean by its ref.", ""]
                lines += [f"- `{x.ref}` ({located(x, index)})" for x in same]
                return error_result("\n".join(lines))
            near = index.closest(ref)
            lines = [f"No entry {quoted(ref)}."]
            if near:
                lines += ["The closest are:", ""] + [f"- **{x.title}** (`{x.ref}`, {located(x, index)})" for x in near]
            return error_result("\n".join(lines))
        page = index.read(e, offset)
        text, left_out = page.text, page.left_out
        lines = [f"# {e.title}", "", f"*{heading_line(e, index)}. {e.url}*", ""]
        if e.parent and e.parent in index.entries:
            p = index.entries[e.parent]
            lines += [f"Part of: {p.title} (`{p.ref}`)", ""]
        if page.offset:
            lines += [f"(Continued from character {page.offset} of {page.total}.)", ""]
        lines.append(text or ("(This heading has no text of its own.)" if not page.offset else "(Nothing more.)"))
        if page.next_offset is not None:
            lines += [
                "",
                f"(Continued: this is characters {page.offset} to {page.next_offset} of {page.total}. "
                f"Read the rest with read_entry, ref `{e.ref}`, offset {page.next_offset}, before relying on it.)",
            ]
        if left_out:
            lines += ["", "This entry is long: its parts, each to read with read_entry:", ""]
            lines += [f"- {c.title} (`{c.ref}`)" for c in left_out]
        if e.also_in:
            lines += ["", "Also printed in " + "; ".join(also_printed(a, index) for a in e.also_in) + "."]
        if e.refs_out:
            lines += ["", "It refers to: " + ", ".join(f"`{r}`" for r in e.refs_out)]
        structured = {
            **summary(e),
            "chapter": e.chapter,
            "pdf_page": e.pdf_page,
            "parent": e.parent,
            "text": text,
            "offset": page.offset,
            "next_offset": page.next_offset,
            "length": page.total,
            "parts": [c.ref for c in left_out],
            "also_in": e.also_in,
            "refs_out": e.refs_out,
        }
        return text_result("\n".join(lines), structured)

    @mcp.tool(annotations=READ_ONLY)
    def references_to(
        ref: Annotated[str, Field(max_length=MAX_REF, description="An entry's ref, e.g. `basic-handbook:vitae`.")],
    ) -> CallToolResult:
        """List the entries, in every book, whose text refers to this one."""
        e = index.resolve(ref)
        if e is None:
            return error_result(f"No entry {quoted(ref)}. Find it with search first.")
        refs = [r for x in [e.ref] + e.aliases for r in index.refs_in.get(x, [])]
        refs = [index.entries[r] for r in dict.fromkeys(refs) if r in index.entries]
        if not refs:
            return text_result(f"Nothing in the rulebooks refers to **{e.title}** (`{e.ref}`).", {"ref": e.ref, "references": []})
        lines = [f"Entries that refer to **{e.title}** (`{e.ref}`):", ""]
        lines += [f"- **{x.title}** (`{x.ref}`, {heading_line(x, index)}): {x.url}" for x in refs]
        return text_result("\n".join(lines), {"ref": e.ref, "references": [summary(x) for x in refs]})

    @mcp.tool(annotations=READ_ONLY)
    def glossary() -> CallToolResult:
        """Setting terms and names that look like typos or inconsistencies but
        are right. Read it before calling a term in the rules a mistake."""
        return text_result(index.glossary or "No glossary.", {"glossary": index.glossary})

    return mcp
