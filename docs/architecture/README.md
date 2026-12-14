# Software architecture

The technical design behind the [product architecture](../product/README.md): the components that build and serve each product feature, one page each. The product pages say *what* a feature does and why. These pages say *how*, with the file formats, tools and services the product pages leave out.

Each page starts with front matter:

```yaml
component: chat_server            # the page's file name
title: Chat server
status: planned                   # existing | planned, as in the product architecture
milestone: rules_in_chat          # for planned work
serves:                           # the product features it builds, by FQN
  - labyrinthe::books::chat::finding
```

The books' build (Typst, `books/lib/`, `scripts/`, CI) is already documented in `CLAUDE.md` and the folders' READMEs, and isn't repeated here. A page here covers a component only when a milestone adds or changes it.

## Rules in chat

Milestone `rules_in_chat` ([product](../product/books/chat/README.md)). Players' chat assistants look the rules up through a small, read-only, public MCP server.

```mermaid
flowchart LR
  subgraph CI["CI (GitHub Actions)"]
    src["books/ sources"] --> typst["Typst build<br>(PDFs, site)"]
    typst --> idx["Rules index<br>(of the release)"]
  end
  idx -- "image with the index<br>(on release, on server code changes)" --> ghcr["GHCR"]
  subgraph Homelab["Homelab Kubernetes"]
    argo["Argo CD +<br>Image Updater"] -- "syncs chat/deploy/" --> gh["GitHub"]
    argo -- "watches latest" --> ghcr
    srv -- "pulls image" --> ghcr
    argo --> srv["Chat server<br>(MCP, Streamable HTTP)"]
    cfd["cloudflared"] --> ing["Traefik<br>(rate limit)"] --> srv
  end
  asst["Player's assistant<br>(Claude, ChatGPT, …)"] -- "search, read_entry, …" --> cf["Cloudflare<br>(TLS)"] --> cfd
  srv -. "links" .-> site["Web site<br>(GitHub Pages)"]
  mon["Probe<br>(GitHub Actions)"] -. "every 5 min" .-> cf
```

| Component | Page | Serves |
| --- | --- | --- |
| Rules index | [rules_index.md](rules_index.md) | reading, browsing, finding, citations, references in chat, glossary |
| Index publishing | [index_publishing.md](index_publishing.md) | editions, up to date, releases |
| Chat server | [chat_server.md](chat_server.md) | connecting, finding, reading, browsing, editions, citations, fair use, availability |
| Connect page | [connect_page.md](connect_page.md) | connecting, web site |
| Deployment | [deployment.md](deployment.md) | availability, up to date, fair use, connecting |
| Monitoring | [monitoring.md](monitoring.md) | availability, up to date |

### Principles
1. **The books stay the single source.** The index is built from the same Typst build as the PDFs and the site, so an assistant reads what the books print. It isn't a second copy that someone edits.
2. **Static first.** Everything that can be computed is computed in CI: text, links, pages, references, the search index. The server only looks things up, so it is small, cheap and has no database.
3. **The books never depend on it.** If the chat server is down, a build, a release and the site carry on (product rule `books::chat` 4).
4. **No personal data.** The server has no accounts and logs no questions, and the ingress keeps request counts only for rate limiting.
5. **Portable hosting.** It runs on the homelab Kubernetes cluster for now. Only [Deployment](deployment.md) and its manifests know that, so moving it changes nothing else.

### Decisions
- **Released rules only:** chat serves the latest release, never unreleased changes. Releases are planned about once a quarter, and a release reaches chat within a day (product `chat::editions`, `chat::freshness`).
- **Rights:** The Labyrinthe Club has agreed for now, and formal agreement is to come (product `chat` 5). Until it is formal, nothing is public: the image, which holds the rules, is a private GHCR package that only the homelab pulls, with the owner's credentials, and the public hostname isn't switched on. Releases still attach the rules index (`rules-index-<version>.zip`), as they attach the PDFs.
- **Host:** the homelab Kubernetes cluster, for now, at no cost to players (product `chat` 6). Argo CD syncs `chat/deploy/` from this repository, and the cluster is reached through its Cloudflare Tunnel, with Traefik as the ingress and kube-prometheus-stack for metrics. Argo CD Image Updater, installed for this, rolls out new images.
- **Address:** `https://rules.christiffer.com/mcp`, until the Club has a domain of its own.

### Open questions
- **Going live:** the Club's formal agreement (see Decisions).
- **The Club's domain:** when it has one, it is added as a second hostname ([Deployment](deployment.md#exposure-and-tls)).
