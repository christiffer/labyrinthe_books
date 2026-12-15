---
component: contributing
title: Contributing (chat server)
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::accounts::sign_in
  - labyrinthe::books::suggestions::accounts::contribution_terms
  - labyrinthe::books::suggestions::accounts::credit
  - labyrinthe::books::suggestions::accounts::privacy
  - labyrinthe::books::suggestions::accounts::suspension
  - labyrinthe::books::suggestions::in_chat
  - labyrinthe::books::suggestions::reporting_problems
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::suggestions::limits
  - labyrinthe::books::chat::connecting
---

# Contributing (chat server)

The [chat server](chat_server.md) gains a second side: contributors sign in, draft suggestions and reports, and the server files them as [requests](requests.md). It is the same code and image (`chat/`), run in a second mode, so that the reading side stays public, stateless and free of personal data.

## Two modes, one image
- **`MODE=read`** (default): what exists, `/mcp`, unchanged. No accounts, no database, no egress.
- **`MODE=contribute`**: the contributor's endpoints below, with the accounts database. One replica (SQLite), its own Deployment, network policy and secrets ([Deployment](deployment.md#contributing)).

Both serve the same index and [sources](source_map.md#the-sources-ship-with-the-index), so a suggestion is drafted against the edition the reading side answers from.

## Endpoints (contribute mode)
| Path | What |
| --- | --- |
| `/contribute/mcp` | The contributor's MCP endpoint: OAuth required (product `chat::connecting` 5). |
| `/contribute/suggest?ref=<book>:<slug>` | The [suggest page](suggest_page.md): the editor the site links to. |
| `/contribute/account` | Choose or change the credited name, agree the terms, close the account. |
| `/contribute/admin` | The committee's page: accounts, email addresses, suspend and lift. |
| `/contribute/oauth/*` | The authorization server for MCP clients (`authorize`, `consent`, `token`, `register`, `revoke`), and Google's callback. |
| `/.well-known/oauth-authorization-server/contribute`, `/.well-known/oauth-protected-resource/contribute/mcp` | Their metadata, at the URLs RFC 8414 and RFC 9728 derive from the issuer `https://<host>/contribute` and the resource `…/contribute/mcp`. |

## Sign-in
- **Google, through OpenID Connect** (product `sign_in`). The server keeps Google's subject id and the email address, never a password (product `sign_in` 2). The first sign-in creates the account and sends the contributor to `/contribute/account` to choose a name and agree the terms (product `contribution_terms` 1). Another provider later is another OIDC client.
- **MCP clients** connect with the protocol's OAuth 2.1 flow: the server is both the resource server and the authorization server, with dynamic client registration, PKCE, and Google as the upstream login. Access tokens last an hour, and refresh tokens 30 days.
  - **Paths:** the issuer is `https://<host>/contribute` and every endpoint is under `/contribute/oauth/`, so the Ingress's path split sends them all to this mode. The MCP SDK's auth handlers are mounted there explicitly (its `create_auth_routes` puts them at the root), and a test fetches every URL the metadata advertises.
  - **Consent:** every authorization shows a consent page, even to a signed-in contributor: it names the client and the host it returns to, and the contributor approves with a form (CSRF token, `frame-ancestors 'none'`). Without it, a client anyone registered could take a signed-in contributor's session and send suggestions in their name.
  - **Clients:** a registered redirect URI must be `https`, or `http` on a loopback address; a code is bound to its client, its redirect URI and its PKCE challenge, and used once; tokens are bound to the resource `…/contribute/mcp` (RFC 8707) and stored hashed.
- **The browser** (suggest and account pages) gets a session cookie, `Secure`, `HttpOnly`, `SameSite=Lax`, on the server's own host. The pages live on the server, not the site, so no third-party cookie is needed.
- **The committee's admin page** signs in with GitHub instead, and admits anyone with write access to the repository, checked through the GitHub App at each sign-in.

## Accounts (SQLite)
| Table | Columns |
| --- | --- |
| `accounts` | id, provider, subject, email, name, terms_version, terms_at, suspended_at, suspended_reason, created_at |
| `sent` | account, kind (`suggestion` or `problem`), at, issue_number: the daily limit's counts and a contributor's own list |
| `sessions` | the browser sessions, account or admin, stored as hashes of their tokens |
| `oauth_*` | clients, codes, tokens (hashed) |

- **Credit:** the chosen name is unique, case-insensitively, so two contributors can't share one. A change applies to later requests only (product `credit` 2).
- **Terms:** `TERMS_VERSION` and the terms' text ship with the server. A newer version sends the contributor back to agree before the next suggestion (product `contribution_terms` 2).
- **Closing an account** deletes its row and tokens; `sent` keeps only the issue numbers, unattributed. Requests already filed keep their credit by name (product `privacy` 2).
- **Suspension** sets `suspended_at`; the sending tools (`draft_suggestion`, `send_suggestion`, `report_problem`) and the suggest page's Send then refuse with the reason. The reading tools offered on `/contribute/mcp` keep working, as does reading in the other mode (product `suspension` 1).
- **Limits:** 20 suggestions and reports per account per rolling 24 hours, counted from `sent` (product `limits` 1). Over the limit, the answer gives the time the next one frees up (product `limits` 2). A server-wide cap (`MAX_REQUESTS_PER_DAY`, 200) stops a flood of new accounts.
- **Backups:** see [Deployment](deployment.md#contributing).

## MCP tools (`/contribute/mcp`)
| Tool | Arguments | Does |
| --- | --- | --- |
| `editable_parts` | `ref` | The entry's editable parts from the source map (field, label, current wording as Markdown), whether its heading can be renamed, or that it is layout and can only be reported. |
| `draft_suggestion` | `ref`, `changes: [{part, text}]`, `note?` | Applies the changes to the edition's sources, runs the [checks](suggestion_checks.md), and returns the diff, the warnings and errors, and a `draft_id`. Sends nothing. |
| `send_suggestion` | `draft_id` | Files the draft as a request and returns its link. Refused if the draft failed its checks. |
| `report_problem` | `ref`, `description` | Files a problem report and returns its link. |
| `my_account` | — | Name, terms, today's count, and the links of the contributor's requests. |

- **Nothing is sent without agreement** (product `in_chat` 1): `send_suggestion` is a separate call, annotated as not read-only, so the client asks the user before calling it. The server instructions tell the assistant to show the diff and wait for the contributor's yes.
- **Only the passages asked about** (product `in_chat` 2): a draft changes only the parts it names, and the diff shows each one.
- Drafts live in memory for an hour, each bound to the account that drafted it; a lost draft is drafted again.
- The tools of the reading side (`search`, `read_entry`, …) are offered here too, so a contributor needs only this connector.

## Filing
- A **GitHub App** (`Labyrinthe suggestions`), installed on the repository with Issues: read and write only, files each request through the REST API, with its labels ([Requests](requests.md)). Its private key is a Kubernetes Secret. It can't push code: [Take-up](take_up.md) uses a second App whose key never leaves GitHub Actions, so a compromise of this internet-facing pod can't reach the books.
- If GitHub refuses or is down, the tool says so and nothing is counted; the draft stays, so the contributor can send it again.
- The server logs no suggestion text and no addresses; it counts filings by kind and outcome ([Monitoring](monitoring.md)).
