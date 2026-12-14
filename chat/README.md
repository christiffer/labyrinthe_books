# Chat server

Rules in chat (#505): a read-only, public [MCP](https://modelcontextprotocol.io) server that lets players' chat assistants look the rules up in the rulebooks. It answers from the **rules index** (`scripts/rules-index.sh`, #504), the latest release's every entry as printed. The design is `docs/architecture/chat_server.md`; the product, `docs/product/books/chat/`.

Python 3.12 with the MCP Python SDK (`MCPServer`, stateless Streamable HTTP with JSON responses), served by uvicorn. Its tools are pinned in a Devbox project of its own, `chat/devbox.json` (Python and uv), so the books' CI doesn't install them, and its dependencies in `uv.lock`.

- `src/labyrinthe_chat/index.py`: the index in memory: entries by ref, alias or title, nearest titles, a BM25 search (names first) and an entry's full text with its sub-entries.
- `src/labyrinthe_chat/server.py`: the tools (`list_books`, `table_of_contents`, `search`, `read_entry`, `references_to`, `glossary`, all read-only) and the instructions every assistant gets, the glossary included.
- `src/labyrinthe_chat/app.py`: the web app: `/mcp`, `/healthz`, `/readyz` (the edition served) and Prometheus metrics on a port of their own.
- `src/labyrinthe_chat/metrics.py`: tool calls by outcome and duration, and the edition served. No arguments or addresses are recorded.
- `tests/`: pytest against `tests/fixtures/index/`, a small made-up index. The rules' text is the Club's and stays out of this folder, which is code (GPL-3.0-or-later).
- `deploy/`: its Kubernetes manifests (Kustomize) for the homelab cluster, which Argo CD syncs from here (#507, `docs/architecture/deployment.md`):
  - namespace (Pod Security restricted);
  - Deployment: 2 replicas spread over nodes, non-root, read-only root filesystem, `MAX_CONCURRENT_REQUESTS` 32 per pod. The image is private on GHCR: it is pulled with the Secret `ghcr-pull` (type `kubernetes.io/dockerconfigjson`), which the homelab repository creates in the namespace;
  - PodDisruptionBudget and Service;
  - the Traefik rate limit, 20 requests a second and bursts of 200 per `Cf-Connecting-IP` (high, since a vendor's assistants share a few egress addresses; the server's concurrency cap protects the host). The header is trusted only because the homelab serves the app's Ingress on a Traefik entrypoint that only cloudflared can reach;
  - NetworkPolicy: only Traefik and Prometheus in, nothing out;
  - ServiceMonitor, and the PrometheusRule with the availability indicator and its burn-rate alerts (the 28-day figure is the probe's monthly report, since Prometheus keeps 10 days).

  `devbox run --config chat deploy-check` builds them and validates them with kubeconform.
- `Dockerfile`: the image, with an index built in (a build context named `index`), non-root, for a read-only root filesystem.

```sh
devbox run --config chat test                 # the tests
devbox run --config chat deploy-check         # validate deploy/ (kustomize, kubeconform)
devbox run rules-index                        # build an index (repository root) -> build/index/
INDEX_DIR=$PWD/build/index METRICS_PORT=0 devbox run --config chat serve   # http://localhost:8000/mcp
docker build --build-context index=build/index -t labyrinthe-chat chat/
```

Try it with the MCP Inspector (`npx @modelcontextprotocol/inspector`, transport "Streamable HTTP", URL `http://localhost:8000/mcp`).

Environment: `INDEX_DIR` (default `/srv/index`), `PORT` (8000), `METRICS_PORT` (9090; 0 for none), `ALLOWED_HOSTS` (comma-separated Host headers to accept; default any, since the server is public).
