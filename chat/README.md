# Chat server

Rules in chat (#505): a read-only, public [MCP](https://modelcontextprotocol.io) server that lets players' chat assistants look the rules up in the rulebooks. It answers from the **rules index** (`scripts/rules-index.sh`, #504), the latest release's every entry as printed. The design is `docs/architecture/chat_server.md`; the product, `docs/product/books/chat/`.

Python 3.12 with the MCP Python SDK (`MCPServer`, stateless Streamable HTTP with JSON responses), served by uvicorn. Its tools are pinned in a Devbox project of its own, `chat/devbox.json` (Python and uv), so the books' CI doesn't install them, and its dependencies in `uv.lock`.

- `src/labyrinthe_chat/index.py`: the index in memory: entries by ref, alias or title, nearest titles, a BM25 search and an entry's full text with its sub-entries, a part at a time when it is long.
- `src/labyrinthe_chat/server.py`: the tools (`list_books`, `table_of_contents`, `search`, `read_entry`, `references_to`, `glossary`, all read-only) and the instructions every assistant gets, the glossary included.
- `src/labyrinthe_chat/app.py`: the web app: `/mcp` behind `McpGate` (Host and Origin checks, the concurrency cap, the tool-call metrics), `/healthz`, `/readyz` (the edition served) and Prometheus metrics on a port of their own.
- `src/labyrinthe_chat/metrics.py`: tool calls by tool and outcome, their duration, and the edition served. No arguments or addresses are recorded.
- `src/labyrinthe_chat/requests.py`: the request format (#560, `docs/architecture/requests.md`): a suggestion or problem report as an issue's title, labels (the kind and `book: <book>` for each book) and body, readable (passage, credit, edition, a diff of each change, the checks' warnings, the note) with the same data in a hidden, versioned `labyrinthe-request` JSON block, which `parse` reads back for Take-up. Standard library only. Nothing a contributor writes can close the block, leave the diff's fence, hide text or mention anyone; the readable diff (then the note) is cut to keep the body within GitHub's limit, never the data, and a request whose data alone is too big is refused. It holds a chosen name for credit, never an address.
- `tests/`: pytest against `tests/fixtures/index/`, a small made-up index. The rules' text is the Club's and stays out of this folder, which is code (GPL-3.0-or-later).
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
