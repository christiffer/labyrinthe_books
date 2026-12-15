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
  - labyrinthe::books::chat::citations
  - labyrinthe::books::chat::fair_use
  - labyrinthe::books::chat::availability
  - labyrinthe::books::content::cross_references::in_chat
---

# Chat server

A remote [MCP](https://modelcontextprotocol.io) server: read-only, public, stateless. It answers assistants' tool calls from the [rules index](rules_index.md). It runs on the homelab Kubernetes cluster (see [Deployment](deployment.md)).

## Protocol
- **Streamable HTTP** at one URL (`https://rules.christiffer.com/mcp`). It is stateless (no session id) and answers every request with JSON, without SSE: every tool answers at once. This is the open standard that Claude, ChatGPT and other clients connect to (product `chat::connecting` 2). Being stateless, any replica can answer any request.
- **No authentication.** No OAuth and no key (product `chat` 1, `chat::connecting` 1). *Planned in Suggestions:* the same image also runs in a second mode, with accounts and sign-in, for sending suggestions ([Contributing](contributing.md)); this mode stays as it is.
- **Server instructions** (sent on `initialize`) tell the assistant to:
  - look rules up rather than answer from memory;
  - quote the text it relies on and give its link;
  - name the edition;
  - say when the books don't cover a question;
  - read the glossary before calling a term a typo.

  The instructions include the glossary, which is about 5 KB. It is also a tool, for clients that drop instructions (product `chat` 3, `chat::citations` 2).

## Tools

All tools are read-only (`readOnlyHint: true`) and answer from the latest release. Every entry they return carries `url`, `edition` (`v26.12.1`) and `book`; `read_entry` also carries `pdf_page` (product `chat::citations` 1).

| Tool | Arguments | Returns | Product |
| --- | --- | --- | --- |
| `list_books` | — | the catalogue in order: title, folder, one-line summary, site and PDF links | browsing |
| `table_of_contents` | `book` | the chapters and their sections, with slugs and links | browsing |
| `search` | `query`, `book?`, `kind?`, `limit?` (10) | the best hits: ref (`<book>:<slug>`), title, kind, a snippet, link | finding |
| `read_entry` | `ref` (a ref, or a title) | the whole entry as printed, `also_in`, `refs_out`; when the ref doesn't match exactly, the five closest titles instead | reading |
| `references_to` | `ref` | the entries that refer to it, in every book | references in chat |
| `glossary` | — | the glossary | glossary |

- `read_entry` never truncates (product `chat::reading` 1). A very long entry (a whole chapter heading) returns its own text and a list of its sub-entries, each one readable on its own.
- Errors are tool results with `isError: true` and a helpful message ("no book `wizard-grimoire`; did you mean `wizards-grimoire`?"), not protocol errors, so the assistant can recover.
- Results are text (Markdown) with `structuredContent` alongside, for clients that use it.

## Implementation
- **Python 3.12**, the language of `scripts/`, using the official MCP Python SDK (`MCPServer`, stateless Streamable HTTP with JSON responses) served by uvicorn. `GET /mcp` answers 405: there is no server-sent stream.
- **The index is baked into the image** (`/srv/index/`) and loaded into memory at start-up: about 10–15 MB of text. The search index (BM25, titles boosted) is built in memory at start-up from `entries.jsonl`, which takes seconds, so it needs no serialised format. The readiness probe passes only once the index is loaded.
- **Endpoints:**
  - `/mcp`: the MCP endpoint.
  - Both on the internal port (with the metrics), never the app's port: the public address serves neither.
  - `/healthz`: liveness.
  - `/readyz`: readiness. It returns the edition being served, and 503 when the index is empty or has no edition.
  - `/metrics`: Prometheus metrics, served on a separate port that isn't exposed outside the cluster.
- Code: `chat/` at the repository root (GPL-3.0-or-later, like the other code), with `pyproject.toml`, `src/labyrinthe_chat/`, `tests/` (pytest against a small fixture index), a `Dockerfile` and its own `README.md`. Its toolchain (uv) goes in a Devbox project of its own, `chat/devbox.json`, like `scripts/authoring/`, so the books' CI doesn't install it.

## Rate limiting (fair use)
Hosted assistants (claude.ai, ChatGPT) call the server from their vendor's cloud, not from the player's device, so many players share one address. The limits are in two layers, sized for a room of players asking at once (product `chat::fair_use` 1):
- **Per address, at the ingress:** a Traefik `rateLimit` middleware keyed on Cloudflare's `Cf-Connecting-IP` header, set high (see [Deployment](deployment.md)) so that it stops floods, not a vendor's many users. Each Traefik pod counts on its own, which is close enough.
- **The route is reachable only through the tunnel:** its Ingress is on a Traefik entrypoint that only cloudflared can reach, not the LAN's load balancer, so nobody can send a forged `Cf-Connecting-IP` from inside the network.
- **For the service as a whole, in the server:** at most `MAX_CONCURRENT_REQUESTS` (32) requests in flight; one more gets 503 with `Retry-After: 1` at once, rather than a queue. This is what protects the host, whoever the traffic comes from.
- **Bounded requests:** queries and other strings have a maximum length, and the number of search terms is capped, so one request can't take seconds of CPU.
- Over a limit: HTTP 429 or 503 with `Retry-After` (product `chat::fair_use` 2). An assistant shows the HTTP error rather than a tool message, which is acceptable for floods.
- The counts live in Traefik's memory for a minute. Nothing else is stored. Access logs for `/mcp` are switched off or IP-anonymised, and the app logs no tool arguments (product `chat::fair_use` 3, `chat::finding` 3).

## Independence
The books' build, releases and the site never call the server. If the homelab is down, only chat lookups stop (product `chat` 4, `chat::availability` 4).
