---
component: chat_server
title: Chat server
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat
  - labyrinthe::books::chat::connecting
  - labyrinthe::books::chat::finding
  - labyrinthe::books::chat::reading
  - labyrinthe::books::chat::browsing
  - labyrinthe::books::chat::editions
  - labyrinthe::books::chat::citations
  - labyrinthe::books::chat::fair_use
  - labyrinthe::books::chat::availability
  - labyrinthe::books::content::cross_references::in_chat
---

# Chat server

A remote [MCP](https://modelcontextprotocol.io) server: read-only, public, stateless. It answers assistants' tool calls from the [rules index](rules_index.md).

## Protocol
- **Streamable HTTP** at one URL (`https://<host>/mcp`). It is stateless (no session id) and answers every request with JSON, without SSE: every tool answers at once. This is the open standard that Claude, ChatGPT and other clients connect to (product `chat::connecting` 2).
- **No authentication.** No OAuth and no key (product `chat` 1, `chat::connecting` 1).
- **Server instructions** (sent on `initialize`) tell the assistant to:
  - look rules up rather than answer from memory;
  - quote the text it relies on and give its link;
  - name the edition;
  - say when the books don't cover a question;
  - read the glossary before calling a term a typo.

  The instructions include the glossary, which is about 5 KB. It is also a tool, for clients that drop instructions (product `chat` 3, `chat::citations` 2).

## Tools

All tools are read-only (`readOnlyHint: true`) and take an optional `edition` (`released` by default, or `upcoming`). Every entry they return carries `url`, `edition` and `book`; `read_entry` also carries `pdf_page` (product `chat::citations` 1).

| Tool | Arguments | Returns | Product |
| --- | --- | --- | --- |
| `list_books` | — | the catalogue in order: title, folder, one-line summary, site and PDF links | browsing |
| `table_of_contents` | `book` | the chapters and their sections, with slugs and links | browsing |
| `search` | `query`, `book?`, `kind?`, `limit?` (10) | the best hits: ref (`<book>:<slug>`), title, kind, a snippet, link | finding |
| `read_entry` | `ref` (a ref, or a title) | the whole entry as printed, `also_in`, `refs_out`, `changed_since_release`; when the ref doesn't match exactly, the five closest titles instead | reading, editions |
| `references_to` | `ref` | the entries that refer to it, in every book | references in chat |
| `glossary` | — | the glossary | glossary |

- `read_entry` never truncates (product `chat::reading` 1). A very long entry (a whole chapter heading) returns its own text and a list of its sub-entries, each one readable on its own.
- Errors are tool results with `isError: true` and a helpful message ("no book `wizard-grimoire`; did you mean `wizards-grimoire`?"), not protocol errors, so the assistant can recover.
- Results are text (Markdown) with `structuredContent` alongside, for clients that use it.

## Rate limiting (fair use)
- Per client IP: about 60 requests a minute, with a burst of 20, generous for a person (product `chat::fair_use` 1). The numbers are to be tuned from real use.
- Over the limit: HTTP 429 with `Retry-After`, and a tool error saying when to try again (`chat::fair_use` 2).
- The counts live in the host's rate limiter, keyed by IP, for a minute. Nothing else is stored, and requests aren't logged with their arguments (`chat::fair_use` 3, `chat::finding` 3).

## Hosting
**Recommended: Cloudflare Workers**, TypeScript, with the official MCP TypeScript SDK.
- The index is served as Workers static assets and read with the `ASSETS` binding. A Worker reads a book's entries on first use and keeps them in memory for the isolate's life.
- The built-in rate-limiting binding does the fair-use limits.
- Workers have no servers to run, and are fast worldwide. The free tier (100k requests a day) covers expected use, and the paid tier is $5 a month.
- If the host is down, nothing else is affected (product `chat` 4, `chat::availability` 4).

Alternatives considered:
- **A Python server on a container host** (Fly.io, Cloud Run): it is the same language as `scripts/`, but it needs scale-to-zero cold starts or an always-on cost, and its own rate limiter.
- **GitHub Pages alone:** it is free, but can't run code, and MCP needs a server.

Code: `chat/` at the repository root (GPL-3.0-or-later, like the other code), with `wrangler.toml`, `src/`, tests (vitest against a small fixture index) and its own `README.md`. Its toolchain (Node, wrangler) goes in a Devbox project of its own, `chat/devbox.json`, like `scripts/authoring/`, so the books' CI doesn't install it.
