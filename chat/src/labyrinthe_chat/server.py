"""The MCP server: read-only tools over the rules index. See
docs/architecture/chat_server.md."""

from __future__ import annotations

import functools
import time
from typing import Annotated, Any, Callable

from mcp.server.mcpserver import MCPServer
from mcp_types import CallToolResult, TextContent, ToolAnnotations
from pydantic import Field

from . import metrics
from .index import Entry, RulesIndex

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


def measured(fn: Callable[..., CallToolResult]) -> Callable[..., CallToolResult]:
    """Count and time each call by outcome (monitoring.md). Arguments are
    never recorded."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> CallToolResult:
        start = time.perf_counter()
        outcome = "server_error"
        try:
            result = fn(*args, **kwargs)
            outcome = "tool_error" if result.is_error else "ok"
            return result
        finally:
            metrics.record(fn.__name__, outcome, time.perf_counter() - start)

    return wrapper


def summary(e: Entry) -> dict:
    return {
        "ref": e.ref,
        "title": e.title,
        "book": e.book,
        "kind": e.kind,
        "url": e.url,
        "edition": e.edition,
    }


def heading_line(e: Entry, index: RulesIndex) -> str:
    book = next((b["title"] for b in index.books if b["book"] == e.book), e.book)
    page = f", page {e.pdf_page}" if e.pdf_page else ""
    return f"{book} ({e.edition}{page}), {e.chapter or ''}".rstrip(", ")


def build_server(index: RulesIndex) -> MCPServer:
    mcp = MCPServer(
        name="labyrinthe-rules",
        title="Labyrinthe rules",
        description="The Labyrinthe LRP rulebooks, read-only.",
        instructions=INSTRUCTIONS.format(edition=index.edition, glossary=index.glossary.strip()),
        version=index.edition,
        website_url=index.manifest.get("site_url"),
    )
    book_ids = index.book_ids

    def unknown_book(book: str) -> CallToolResult:
        import difflib

        near = difflib.get_close_matches(book, book_ids, n=1)
        hint = f" Did you mean `{near[0]}`?" if near else ""
        return error_result(f"There is no book `{book}`.{hint} `list_books` lists them.")

    @mcp.tool(annotations=READ_ONLY)
    @measured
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
    @measured
    def table_of_contents(
        book: Annotated[str, Field(description="The book's id, from list_books, e.g. `wizards-grimoire`.")],
    ) -> CallToolResult:
        """A book's chapters and their sections, with each section's ref (for
        read_entry) and link."""
        b = next((x for x in index.books if x["book"] == book), None)
        if b is None:
            return unknown_book(book)
        lines = [f"# {b['title']} ({index.edition})", ""]
        for ch in b["chapters"]:
            lines.append(f"## {ch['title']}")
            for s in ch["sections"]:
                indent = "  " * (s["level"] - 2)
                lines.append(f"{indent}- {s['title']} (`{s['ref']}`)")
            lines.append("")
        return text_result("\n".join(lines).strip(), {"edition": index.edition, **b})

    @mcp.tool(annotations=READ_ONLY)
    @measured
    def search(
        query: Annotated[str, Field(description="Words to look for: a name, or words from the rule.")],
        book: Annotated[str | None, Field(description="Only this book (an id from list_books).")] = None,
        kind: Annotated[
            str | None,
            Field(
                description="Only this kind of entry: heading, class, race, race-table, status, power "
                "(a spell, miracle or ability), post-8th-ability, guild, feature, levelled, stat or table."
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
            where = f" in `{book}`" if book else ""
            return text_result(f"Nothing in the rulebooks{where} matches \"{query}\".", {"results": []})
        lines = [f"Results for \"{query}\" ({index.edition}):", ""]
        for h in hits:
            e = h.entry
            lines.append(f"- **{e.title}** (`{e.ref}`, {e.kind}, {heading_line(e, index)}): {h.snippet}")
        return text_result("\n".join(lines), {"results": [{**summary(h.entry), "snippet": h.snippet} for h in hits]})

    @mcp.tool(annotations=READ_ONLY)
    @measured
    def read_entry(
        ref: Annotated[
            str,
            Field(description="An entry's ref from search or table_of_contents (`wizards-grimoire:shatter-touch`), or its exact title."),
        ],
    ) -> CallToolResult:
        """Read an entry in full, exactly as the book prints it, with its link,
        its page in the printed book and the other entries it refers to."""
        e = index.resolve(ref)
        if e is None:
            same = index.same_title(ref)
            if len(same) > 1:
                lines = [f"Several entries are called \"{same[0].title}\": read the one you mean by its ref.", ""]
                lines += [f"- `{x.ref}` ({x.kind}, {heading_line(x, index)})" for x in same]
                return error_result("\n".join(lines))
            near = index.closest(ref)
            lines = [f"No entry `{ref}`."]
            if near:
                lines += ["The closest are:", ""] + [f"- **{x.title}** (`{x.ref}`, {heading_line(x, index)})" for x in near]
            return error_result("\n".join(lines))
        text, left_out = index.full_text(e)
        lines = [f"# {e.title}", "", f"*{heading_line(e, index)}. {e.url}*", ""]
        if e.parent and e.parent in index.entries:
            p = index.entries[e.parent]
            lines += [f"Part of: {p.title} (`{p.ref}`)", ""]
        lines.append(text or "(This heading has no text of its own.)")
        if left_out:
            lines += ["", "This entry is long: its parts, each to read with read_entry:", ""]
            lines += [f"- {c.title} (`{c.ref}`)" for c in left_out]
        if e.also_in:
            lines += ["", "Also printed in: " + ", ".join(f"`{b}`" for b in e.also_in)]
        if e.refs_out:
            lines += ["", "It refers to: " + ", ".join(f"`{r}`" for r in e.refs_out)]
        structured = {
            **summary(e),
            "chapter": e.chapter,
            "pdf_page": e.pdf_page,
            "parent": e.parent,
            "text": text,
            "parts": [c.ref for c in left_out],
            "also_in": e.also_in,
            "refs_out": e.refs_out,
        }
        return text_result("\n".join(lines), structured)

    @mcp.tool(annotations=READ_ONLY)
    @measured
    def references_to(
        ref: Annotated[str, Field(description="An entry's ref, e.g. `basic-handbook:vitae`.")],
    ) -> CallToolResult:
        """List the entries, in every book, whose text refers to this one."""
        e = index.resolve(ref)
        if e is None:
            return error_result(f"No entry `{ref}`. Find it with search first.")
        refs = [r for x in [e.ref] + e.aliases for r in index.refs_in.get(x, [])]
        refs = [index.entries[r] for r in dict.fromkeys(refs) if r in index.entries]
        if not refs:
            return text_result(f"Nothing in the rulebooks refers to **{e.title}** (`{e.ref}`).", {"ref": e.ref, "references": []})
        lines = [f"Entries that refer to **{e.title}** (`{e.ref}`):", ""]
        lines += [f"- **{x.title}** (`{x.ref}`, {heading_line(x, index)})" for x in refs]
        return text_result("\n".join(lines), {"ref": e.ref, "references": [summary(x) for x in refs]})

    @mcp.tool(annotations=READ_ONLY)
    @measured
    def glossary() -> CallToolResult:
        """Setting terms and names that look like typos or inconsistencies but
        are right. Read it before calling a term in the rules a mistake."""
        return text_result(index.glossary or "No glossary.", {"glossary": index.glossary})

    return mcp
