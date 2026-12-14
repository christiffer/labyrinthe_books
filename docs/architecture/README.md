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
    typst --> idx["Rules index<br>(per edition)"]
  end
  idx -- "released: on release<br>upcoming: on push to main" --> srv
  subgraph Host["Host"]
    srv["Chat server<br>(MCP, Streamable HTTP)"]
  end
  asst["Player's assistant<br>(Claude, ChatGPT, …)"] -- "search, read_entry, …" --> srv
  srv -. "links" .-> site["Web site<br>(GitHub Pages)"]
  mon["Monitoring"] -. "probes" .-> srv
```

| Component | Page | Serves |
| --- | --- | --- |
| Rules index | [rules_index.md](rules_index.md) | reading, browsing, finding, citations, references in chat, glossary |
| Index publishing | [index_publishing.md](index_publishing.md) | editions, up to date, releases |
| Chat server | [chat_server.md](chat_server.md) | connecting, finding, reading, browsing, citations, fair use, availability |
| Connect page | [connect_page.md](connect_page.md) | connecting, web site |
| Monitoring | [monitoring.md](monitoring.md) | availability, up to date |

### Principles
1. **The books stay the single source.** The index is built from the same Typst build as the PDFs and the site, so an assistant reads what the books print. It isn't a second copy that someone edits.
2. **Static first.** Everything that can be computed is computed in CI: text, links, pages, references, the search index. The server only looks things up, so it is small, cheap and has no database.
3. **The books never depend on it.** If the chat server is down, a build, a release and the site carry on (product rule `books::chat` 4).
4. **No personal data.** The server has no accounts, logs no questions, and keeps request counts only for rate limiting.

### Open questions
- **Rights:** The Labyrinthe Club's agreement to serve the rules to third-party assistants, before anything goes live.
- **Host and cost:** who holds the hosting account. The recommendation, [Cloudflare Workers](chat_server.md#hosting), fits its free tier.
- **Address:** a domain of the Club's, or the host's default (`*.workers.dev`).
