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
- **Rights:** The Labyrinthe Club has agreed for now, and formal agreement is to come (product `chat` 5). Until it is formal, the service isn't public: the public hostname isn't switched on. The image is a public GHCR package, like the repository, the site and the PDFs, which already publish the same rules; releases attach the rules index (`rules-index-<version>.zip`), as they attach the PDFs.
- **Host:** the homelab Kubernetes cluster, for now, at no cost to players (product `chat` 6). Argo CD syncs `chat/deploy/` from this repository, and the cluster is reached through its Cloudflare Tunnel, with Traefik as the ingress and kube-prometheus-stack for metrics. Argo CD Image Updater, installed for this, rolls out new images.
- **Address:** `https://rules.christiffer.com/mcp`, until the Club has a domain of its own.

### Open questions
- **Going live:** the Club's formal agreement (see Decisions).
- **The Club's domain:** when it has one, it is added as a second hostname ([Deployment](deployment.md#exposure-and-tls)).

## Suggestions

Milestone `suggestions` ([product](../product/books/suggestions/README.md)). Contributors sign in and suggest changes to the wording, from chat or from the site. Each one is filed as a labelled GitHub issue (a *request*), and the committee turns the ones it takes up into pull requests with `/take-up`.

```mermaid
flowchart LR
  subgraph CI["CI (GitHub Actions)"]
    src["books/ sources"] --> idx["Rules index<br>+ source map + sources"]
    takeup["take-up.yml"] -- "draft PR" --> pr["Pull request<br>(checks, preview)"]
  end
  idx -- "image" --> ghcr["GHCR"]
  subgraph Homelab["Homelab Kubernetes"]
    read["Chat server<br>MODE=read (2 replicas)"]
    contrib["Chat server<br>MODE=contribute (1 replica)"] --- db[("SQLite<br>accounts")]
  end
  ghcr --> read & contrib
  asst["Contributor's assistant"] -- "/contribute/mcp (OAuth)" --> contrib
  site["Web site"] -- "Suggest an edit" --> page["/contribute/suggest"] --> contrib
  contrib -- "sign in" --> google["Google"]
  contrib -- "GitHub App:<br>issue + labels" --> issue["Request<br>(issue)"]
  committee["Committee"] -- "/take-up" --> issue --> takeup
```

| Component | Page | Serves |
| --- | --- | --- |
| Source map | [source_map.md](source_map.md) | what can be changed, checks before sending, filing |
| Requests (issues) | [requests.md](requests.md) | filing, reporting a problem, credit |
| Contributing (chat server) | [contributing.md](contributing.md) | accounts, sign-in, terms, credit, privacy, suspension, in chat, reporting, filing, limits, connecting |
| Suggestion checks | [suggestion_checks.md](suggestion_checks.md) | checks before sending, what can be changed |
| Suggest page | [suggest_page.md](suggest_page.md) | on the site, web site |
| Take-up | [take_up.md](take_up.md) | filing, credit, release notes |
| Deployment, Monitoring | [deployment.md](deployment.md#contributing), [monitoring.md](monitoring.md#contributing) | the contribute mode's hosting |
| Runbook | [suggestions_runbook.md](suggestions_runbook.md) | getting it going and running it: keys, homelab, smoke test, switching on and off |

### Principles
1. **A suggestion is an issue, never a pull request.** Contributors file requests; only the committee opens pull requests, which go through the checks, preview and review that exist.
2. **Reading stays as it is.** The contribute side is a second mode of the same image, in its own Deployment. The reading side keeps no accounts, no database and no egress, so the Rules in chat principles still hold for it.
3. **Personal data in one place.** Email addresses live only in the contribute mode's database and on the committee's admin page; requests carry the chosen name.
4. **Suggestions are against the edition read.** The server drafts against the released sources it ships with; Take-up merges the change into main and leaves overlaps to the committee.
5. **Cheap checks first, the full build after.** The server runs the checks that take under a second; the full build runs on the committee's pull request.

### Decisions
- **Issues, labelled** `suggestion` or `problem report` and `book: <book>`, filed by a GitHub App, not a pull request per suggestion.
- **Chat:** a second connector address, `/contribute/mcp`, that requires sign-in; the reading address stays open.
- **Where:** the chat server, extended with a contribute mode (same code and image), rather than a new service.
- **Storage:** SQLite, on a volume, backed up nightly.
- **Taking up:** a `/take-up` command on the request opens the pull request.
- **Sign-in:** Google first.

### Open questions
- **Contribution terms:** their wording needs The Labyrinthe Club's agreement before contributing is switched on (`SUGGEST_URL`).
- **Privacy notice:** what the published notice says, and who answers requests about it.
- **Depends on Rules in chat going live** (#508).

## One site

Milestone `one_site` ([product](../product/architecture/milestones.md#one-site)). The web site moves from GitHub Pages to the homelab, on the same origin as Rules in chat and Suggestions, so that a reader signs in once for the whole site and earlier editions stay online.

```mermaid
flowchart LR
  subgraph CI["CI (GitHub Actions)"]
    rel["release.yml"] --> zips["site-&lt;version&gt;.zip<br>(every full release)"]
    zips --> img["Site image<br>latest at /, earlier at /vYY.MM.N/"]
  end
  img --> ghcr["GHCR"]
  subgraph Homelab["Homelab Kubernetes (namespace labyrinthe)"]
    ing["Traefik"] -- "/mcp" --> read["Chat server<br>MODE=read"]
    ing -- "/contribute/" --> contrib["Chat server<br>MODE=contribute"]
    ing -- "everything else" --> site["Site<br>(static file server)"]
  end
  ghcr --> site & read & contrib
  reader["Reader's browser"] --> cf["Cloudflare<br>(TLS, cache)"] --> ing
  pages["GitHub Pages<br>(redirects only)"] -. "same page and anchor" .-> cf
```

| Component | Page | Serves |
| --- | --- | --- |
| Site hosting | [site_hosting.md](site_hosting.md) | web site, signed in across the site, earlier editions, suggesting on the site, availability |

### Principles
1. **One origin.** The site, `/mcp` and `/contribute/` share `rules.christiffer.com`, so the session reaches every page and the contribute pages use the site's own styles.
2. **Pages stay static and the same for everyone.** Who is signed in comes from one small, uncached call, so every page can be cached at the edge.
3. **Still pulled, never pushed.** The site ships as an image, rolled out like the chat server's.

### Decisions
- **Host:** the homelab, accepting that a homelab outage takes reading the site down too. The PDFs stay on each GitHub release. When the service is official, it moves to a hosted VPS or similar.
- **The old address** keeps a redirect site on GitHub Pages, which keeps each page and anchor.
- **The site switches first.** The hostname goes public for the site alone, before the Club's formal agreement for chat. `/mcp` and `/contribute/` are routed only when each service goes public ([Site hosting](site_hosting.md#switching-over)).
- **Earlier editions' PDFs** link to each release's assets on GitHub, not copies in the image.
