# Chat server

Rules in chat (#505): a read-only, public [MCP](https://modelcontextprotocol.io) server that lets players' chat assistants look the rules up in the rulebooks. It answers from the **rules index** (`scripts/rules-index.sh`, #504), the latest release's every entry as printed. The design is `docs/architecture/chat_server.md`; the product, `docs/product/books/chat/`.

Python 3.12 with the MCP Python SDK (`MCPServer`, stateless Streamable HTTP with JSON responses), served by uvicorn. Its tools are pinned in a Devbox project of its own, `chat/devbox.json` (Python and uv), so the books' CI doesn't install them, and its dependencies in `uv.lock`.

- `src/labyrinthe_chat/index.py`: the index in memory: entries by ref, alias or title, nearest titles, a BM25 search and an entry's full text with its sub-entries, a part at a time when it is long.
- `src/labyrinthe_chat/server.py`: the tools (`list_books`, `table_of_contents`, `search`, `read_entry`, `references_to`, `glossary`, all read-only) and the instructions every assistant gets, the glossary included.
- `src/labyrinthe_chat/app.py`: the web app: `/mcp` behind `McpGate` (Host and Origin checks, the concurrency cap, the tool-call metrics), `/healthz`, `/readyz` (the edition served) and Prometheus metrics on a port of their own.
- `src/labyrinthe_chat/checks.py`: Suggestions (#562): a draft's checks before it can be sent, for the contributor's MCP tools and the suggest page (`docs/architecture/suggestion_checks.md`). Pure: no network, no database. It reads the index's source map (`sources.json`) and sources (`sources/`, #559). See [Suggestion checks](#suggestion-checks).
- `src/labyrinthe_chat/metrics.py`: tool calls by tool and outcome, their duration, and the edition served. No arguments or addresses are recorded.
- `src/labyrinthe_chat/requests.py`: the request format (#560, `docs/architecture/requests.md`): a suggestion or problem report as an issue's title, labels (the kind and `book: <book>` for each book) and body, readable (passage, credit, edition, a diff of each change, the checks' warnings, the note) with the same data in a hidden, versioned `labyrinthe-request` JSON block, which `parse` reads back for Take-up. Standard library only. Nothing a contributor writes can close the block, leave the diff's fence, hide text or mention anyone; the readable diff (then the note) is cut to keep the body within GitHub's limit, never the data, and a request whose data alone is too big is refused. It holds a chosen name for credit, never an address.
- `tests/`: pytest against `tests/fixtures/index/`, a small made-up index, with made-up sources (`sources.json`, `sources/`) for the suggestion checks, one test per message. The rules' text is the Club's and stays out of this folder, which is code (GPL-3.0-or-later).
- `deploy/`: its Kubernetes manifests (Kustomize) for the homelab cluster, which Argo CD syncs from here (#507, `docs/architecture/deployment.md`):
  - namespace (Pod Security restricted);
  - Deployment: 2 replicas spread over nodes, non-root, read-only root filesystem, `MAX_CONCURRENT_REQUESTS` 32 per pod. The image is public on GHCR, so it needs no pull secret;
  - PodDisruptionBudget and Service;
  - the Traefik rate limit, 20 requests a second and bursts of 200 per `Cf-Connecting-IP` (high, since a vendor's assistants share a few egress addresses; the server's concurrency cap protects the host). The header is trusted only because the homelab serves the app's Ingress on a Traefik entrypoint that only cloudflared can reach;
  - NetworkPolicy: only Traefik and Prometheus in, nothing out;
  - ServiceMonitor, and the PrometheusRule with the availability indicator and its burn-rate alerts (the 28-day figure is the probe's monthly report, since Prometheus keeps 10 days).

  `devbox run --config chat deploy-check` builds them and validates them with kubeconform.
- `Dockerfile`: the image, with an index built in (a build context named `index`), non-root, for a read-only root filesystem. CI publishes it to `ghcr.io/christiffer/labyrinthe-chat` (`.github/workflows/chat-image.yml`): `latest` is main's code with the latest full release's index. The package is public (set so by hand after its first push), and the homelab pulls it anonymously.

```sh
devbox run --config chat test                 # the tests
devbox run --config chat deploy-check         # validate deploy/ (kustomize, kubeconform)
devbox run rules-index                        # build an index (repository root) -> build/index/
INDEX_DIR=$PWD/build/index METRICS_PORT=0 devbox run --config chat serve   # http://localhost:8000/mcp
docker build --build-context index=build/index -t labyrinthe-chat chat/
```

Try it with the MCP Inspector (`npx @modelcontextprotocol/inspector`, transport "Streamable HTTP", URL `http://localhost:8000/mcp`).

## Environment

- `INDEX_DIR`: the rules index (default `/srv/index`).
- `PORT`: the app's port (8000). `METRICS_PORT`: the metrics port (9090; 0 for none).
- `ALLOWED_HOSTS`: comma-separated Host headers `/mcp` accepts; others get a 421. Default: any. A name matches with any port or none (`rules.example.org` matches `rules.example.org:443`), `name:*` any port, `name:port` that port only, `*` anything.
- `ALLOWED_ORIGINS`: comma-separated Origin headers `/mcp` accepts; others get a 403. Default: any. `https://claude.ai`, or `http://localhost:*` for any port. A request without an Origin is always accepted.
- `MAX_CONCURRENT_REQUESTS`: requests to `/mcp` served at once (default 32). Past it, a request is answered at once with a 503 and `Retry-After: 1`, rather than queued. The chat vendors' connectors reach the server from a few egress addresses, so the ingress's per-address rate limit is high, and this cap is what protects the host.

The server is public and read-only, so by default it checks neither Host nor Origin: behind Cloudflare and Traefik the Host is the public name, and on a developer's machine `127.0.0.1` or `localhost`, and both work unset. DNS-rebinding protection only matters for a server on a private network; to pin the public name, set `ALLOWED_HOSTS=rules.example.org` and leave `ALLOWED_ORIGINS` unset (or list the chat apps' origins), since assistants in a browser send their own Origin.

## Behaviour

- `search` takes a query of at most 500 characters and uses its first 32 distinct words that are in the index. Words are compared normalised: NFKC, typographic quotes and dashes as ASCII, accents stripped, case folded, then stemmed with the English Snowball (Porter2) stemmer, so "Accurséd" finds "Accursed" and "cured" finds "cure". `kind` is one of the index's kinds (the schema lists them). An empty result says which filters it applied and to search again without them.
- Ranking: BM25 over title (four times), kind, book and text, weighted by book (the Basic Handbook up, the setting books World of Primus and Other Realms down: `BOOK_WEIGHT`); an exact title first, then a title with a qualifier ("Shatter" finds "Shatter (Touch)"); between entries of the same title, the core rules, the shallower heading and a book's first entry of the title. Each result names the entry or section it is part of, to tell same-named sections apart.
- `read_entry` returns an entry with its sub-entries while that fits in 40,000 characters, and otherwise lists the sub-entries to read one by one. An entry longer than that on its own comes a part at a time: the answer says it is continued and gives the `offset` to read the rest with.
- `/mcp` accepts POST only (GET is a 405: the server is stateless and offers no SSE stream) and bodies up to 64 KiB (413 past it).
- `/readyz` is a 503 when the index has no entries or no edition.
- Metrics (`docs/architecture/monitoring.md`): `chat_tool_calls_total{tool, outcome}` and `chat_tool_call_duration_seconds{tool, outcome}`, every `tools/call` counted once from its arrival, with outcome `ok`, `tool_error`, `invalid_args` (bad arguments, an unknown tool, a malformed call), `server_error` or `overloaded` (refused by the cap). A call to a tool that doesn't exist has the tool `unknown`. Every series exists from zero. `chat_requests_overloaded_total` counts every refused request, of any method, and `chat_requests_in_flight` those being served.

## Suggestion checks

`Checker.load(INDEX_DIR)` reads the source map, the sources, `entries.jsonl` (the targets), `refs_in.json`, `books.json` and the glossary (`sources/GLOSSARY.md`).

- `editable_parts(ref)`: the target's parts, in the order printed, each with its index, an `id` (`<file>#<field>`, or `<file>#<section>` with `~n` for a repeated heading), a label ("Description", "Range", "Level 3", "Level 3, Life", "Row 2, Cost", a Markdown section by its heading; a label repeated across tables or files gets the table's or file's title in front), its current wording as Markdown (a number as written, with `number` `int` or `float`), its `keep` lines, the books that print it, and the heading it may rename; and the target's `layout`, `renameable` and `books`. An unknown ref raises `UnknownTarget`.
- `apply(ref, changes)`: `changes` is `[{part, text?, heading?}]`, `part` an index, id or label. It returns a `Draft`: the changed files' new contents, each part's before and after, `errors` (the suggestion can't be sent), `warnings` (what the checks point out: it goes with the suggestion without stopping it, product `before_sending` 5), `ok` and `diff()`. Every issue has a `code`, a plain-English `message` that says where and how to fix it, and the `part`.

A changed data-file value replaces only that value's bytes, in its own style (a `|-` block stays a block, a quoted value keeps its quotes, a plain one that gains a line break becomes a `|-` block, a number stays a number of its type), so the rest of the file, its indentation and comments are untouched. A contributor's text is kept with Unix line ends, no spaces at line ends and no blank lines around it.

A renamed heading keeps its target: it is written as HTML with its old slug as its id (`<h3 id="life-points">Hit Points</h3>`, CLAUDE.md "A shared title") unless it has an id already, so every pointer to it keeps working. A heading inside a data file's prose field is renamed the same way, inside the field. Since link addresses can't change either, references can't break, and there is no reference check of its own.

| Code | | When |
| --- | --- | --- |
| `layout` | error | the target's words are set in a chapter's layout: report it instead |
| `unknown-part`, `duplicate-part`, `no-change` | error | the changes don't name the target's parts, name one twice, or change nothing |
| `empty` | error | a part would be left empty: report it instead |
| `not-a-number` | error | a number's new value isn't a number of its type |
| `link-changed` | error | a link's address was changed, or the link removed (its words may change) |
| `include-changed` | error | an include or power line was changed, removed, or no longer on a line of its own (the part's `keep`) |
| `html-changed` | error | a rune (`<glyph>…</glyph>`, whole) or other HTML already there was changed or removed |
| `new-link`, `new-image`, `new-include`, `new-comment`, `new-rune`, `new-html`, `new-code` | error | markup beyond words, bold and italics was added |
| `trap` | error | a line newly starts a list, heading, quote, table, code block or rule; the message gives the escaped form (`\+ 1 NAC`) |
| `heading-in-text` | error | a heading inside a part's text was reworded or removed as text, not renamed as a heading |
| `schema` | error | the changed data file no longer fits the schema its first line names |
| `too-long` | error | a part grows by more than 5,000 characters |
| `not-renameable`, `heading-empty`, `heading-markup` | error | a heading renamed where it can't be (an entry's title), or to nothing, or with markup |
| `unreadable` | error | the new wording can't be written into the file |
| `glossary` | pointed out | a glossary term is removed or changed (matched as written when it has a capital, in any case otherwise; plurals too); quotes its entry |
| `renamed-referenced` | pointed out | a renamed heading is named by other text (`refs_in`), whose wording still names the old heading; lists it |
| `shared` | pointed out | the part is printed by several books; names them |
