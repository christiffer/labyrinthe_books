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
| `/contribute/confirm/<id>` | Confirms a draft sent from a chat whose client can't ask in the chat. |
| `/contribute/account` | Choose or change the credited name, agree the terms, close the account. |
| `/contribute/admin` | The committee's page: accounts, email addresses, suspend and lift. |
| `/contribute/oauth/*` | The authorization server for MCP clients (`authorize`, `consent`, `token`, `register`, `revoke`), and Google's callback. |
| `/.well-known/oauth-authorization-server/contribute`, `/.well-known/oauth-protected-resource/contribute/mcp` | Their metadata, at the URLs RFC 8414 and RFC 9728 derive from the issuer `https://<host>/contribute` and the resource `…/contribute/mcp`. The authorization server's is also at `/.well-known/oauth-authorization-server`, for clients that look only at the root (the Ingress already sends `/.well-known/oauth-*` here). |

## Sign-in
- **Google, through OpenID Connect** (product `sign_in`). The server keeps Google's subject id and the email address, never a password (product `sign_in` 2). The first sign-in creates the account and sends the contributor to `/contribute/account` to choose a name and agree the terms (product `contribution_terms` 1). Another provider later is another OIDC client.
- **MCP clients** connect with the protocol's OAuth 2.1 flow: the server is both the resource server and the authorization server, with dynamic client registration, PKCE, and Google as the upstream login. Access tokens last an hour, and refresh tokens 30 days.
  - **Paths:** the issuer is `https://<host>/contribute` and every endpoint is under `/contribute/oauth/`, so the Ingress's path split sends them all to this mode. The MCP SDK's auth handlers are mounted there explicitly (its `create_auth_routes` puts them at the root), and a test fetches every URL the metadata advertises.
  - **Consent:** every authorization shows a consent page, even to a signed-in contributor: it leads with the host the client returns to, gives the client's name as one it chose itself, says whether it can send after asking in the chat (a trusted client, below) or only with a confirmation on the site, and the contributor approves with a form (CSRF token, `frame-ancestors 'none'`). Without it, a client anyone registered could take a signed-in contributor's session and send suggestions in their name.
  - **Clients:** a registered redirect URI must be `https`, or `http` on a loopback address; a code is bound to its client, its redirect URI and its PKCE challenge, and used once (two exchanges at the same moment: one wins, and the other revokes what it gave); tokens are bound to the resource `…/contribute/mcp` (RFC 8707) and stored hashed. A refresh rotates the pair; the old refresh token is kept, marked used, and presenting it again revokes the whole grant (OAuth 2.1 §4.3.1).
  - **Registration** is open to anyone, so it is kept small: a 16 KB body; only the fields used are stored (redirect URIs, at most 10 of 2,000 characters; the name, cut to 80; auth method, grant and response types, scope); `jwks` and `jwks_uri` are refused. A client with no code an hour after registering is forgotten, and past 500 such clients registering answers 503 until they are. The proxy's rate limit applies too.
  - **Trusted clients:** an elicitation's answer comes from the client itself, and anyone can register a client named "Claude" and send a contributor its sign-in link. So agreement in the chat is trusted only from a client whose redirect URIs are all `https` on a host of `TRUSTED_CLIENT_HOSTS` (or a subdomain; default `claude.ai`, `claude.com`, `chatgpt.com`): a code, and so a token, only ever reaches that assistant. Every other client (a local one on a loopback address too) gets the confirm link, which needs the contributor's own browser session.
- **The browser** (suggest and account pages) gets a session cookie, `Secure`, `HttpOnly`, `SameSite=Lax`, on the server's own host. The pages live on the server, not the site, so no third-party cookie is needed.
- **The committee's admin page** signs in with GitHub instead (a GitHub OAuth app, separate from the filing App), and admits anyone with write access to the repository: the rules committee is the repository's writers. The check uses the person's own token at sign-in, which isn't kept, so an admin session lasts an hour.

**Test mode.** For trying it on a developer's own computer, `DEV_NO_AUTH=1` (`chat/src/labyrinthe_chat/contribute/dev.py`; `devbox run --config chat dev`) turns sign-in off: the browser signs in as any name through a local form, the admin page takes any session, and `/contribute/mcp` takes requests without a token as one test account that can send at once, with in-chat agreement asked of any client. Without the filing App, requests are written to files rather than filed. It refuses to start unless `PUBLIC_URL` is on localhost and the server listens on a loopback address, warns at start, marks every page with a banner and tells assistants it is a test server; the manifests never set it, which a test checks. See `chat/README.md`, Running a test version locally.

## Accounts (SQLite)
| Table | Columns |
| --- | --- |
| `accounts` | id, provider, subject, email, name, terms_version, terms_at, suspended_at, suspended_reason, created_at |
| `sent` | account, kind (`suggestion` or `problem`), at, issue_number: the daily limit's counts and a contributor's own list |
| `sessions` | the browser sessions, account or admin, stored as hashes of their tokens |
| `oauth_*` | clients, codes, tokens (hashed; a rotated refresh token kept, marked used, until it expires) |

- **Credit:** the chosen name is unique, case-insensitively, so two contributors can't share one. A change applies to later requests only (product `credit` 2).
- **Terms:** `TERMS_VERSION` and the terms' text ship with the server. A newer version sends the contributor back to agree before the next suggestion (product `contribution_terms` 2).
- **Closing an account** deletes its row and tokens; `sent` keeps only the issue numbers, unattributed. Requests already filed keep their credit by name (product `privacy` 2).
- **The anonymous marker** (product `suspension` 3, `privacy` 3): closing a suspended account, or one with sends in the last 24 hours, keeps a row in `closed` with an HMAC of `provider:subject` (keyed with a secret, so it can't be matched against a list of addresses), the suspension and its reason, and when its sends were made. A sign-in whose HMAC matches applies them to the new account. The row goes once it is neither suspended nor within the 24 hours.
- **Suspension** sets `suspended_at`; the sending tools (`draft_suggestion`, `send_suggestion`, `draft_report`, `send_report`) and the suggest page's Send then refuse with the reason. The reading tools offered on `/contribute/mcp` keep working, as does reading in the other mode (product `suspension` 1).
- **Limits:** 20 suggestions and reports per account per rolling 24 hours, 3 for an account less than a week old, counted from `sent` (product `limits` 1). A total for everyone (`MAX_REQUESTS_PER_DAY`, 200, the committee's setting) stops a flood of new accounts (product `limits` 2). Over either, the answer says which and gives the time the next one frees up (product `limits` 3); the total reaching 80% is alerted ([Monitoring](monitoring.md)).
- **Backups:** see [Deployment](deployment.md#contributing).

## MCP tools (`/contribute/mcp`)
| Tool | Arguments | Does |
| --- | --- | --- |
| `editable_parts` | `ref` | The entry's editable parts from the source map (field, label, current wording as Markdown), whether its heading can be renamed, or that it is layout and can only be reported. |
| `draft_suggestion` | `ref`, `changes: [{part, text}]`, `note?` | Applies the changes to the edition's sources, runs the [checks](suggestion_checks.md), and returns the diff, the warnings and errors, and a `draft_id`. Sends nothing. |
| `send_suggestion` | `draft_id` | Asks the contributor to agree (below), then files the draft as a request and returns its link. Refused if the draft failed its checks. |
| `draft_report` | `ref`, `description`, `also?` | Drafts a problem report and returns it with a `draft_id`; `also` names more passages it is about (two books that disagree), whose books it is labelled with too. Sends nothing. |
| `send_report` | `draft_id` | Asks the contributor to agree, then files the report and returns its link. |
| `my_account` | — | Name, terms, today's count, and the links of the contributor's requests. |

- **Nothing is sent without agreement** (product `in_chat` 1, 3): the server asks the contributor itself; the assistant can't agree for them.
  - Where the client is trusted (above) and supports MCP **elicitation**, `send_*` asks through it, showing the diff (or the report) and a yes/no; only "yes" files it. The endpoint is stateless, so a client can be asked only on protocol 2026-07-28, whose input-required round trip carries the question in the call itself (its state sealed with a key from `SESSION_SECRET` and bound to the account); a client on an older protocol gets the confirm link. Nobody is asked to agree to a send that would be refused anyway (suspended, failed checks, no name or terms, over a limit).
  - Otherwise `send_*` files nothing and returns a **confirm link**, `/contribute/confirm/<id>`, valid for an hour and only for the account that drafted it. The contributor opens it in the browser (signed in), sees the same diff and confirms with a form (CSRF-protected); the draft is filed then.
  - The tools stay annotated as not read-only, and the server instructions still tell the assistant to show the diff first.
- **Only the passages asked about** (product `in_chat` 2): a draft changes only the parts it names, and the diff shows each one.
- Drafts live in memory for an hour, each bound to the account that drafted it, behind a lock (the drafting tools run in worker threads); a lost draft is drafted again.
- The tools of the reading side (`search`, `read_entry`, …) are offered here too, so a contributor needs only this connector.

## Filing
- A **GitHub App** (`Labyrinthe suggestions`), installed on the repository with Issues: read and write only, files each request through the REST API, with its labels ([Requests](requests.md)). Its private key is a Kubernetes Secret. It can't push code: [Take-up](take_up.md) uses a second App whose key never leaves GitHub Actions, so a compromise of this internet-facing pod can't reach the books.
- If GitHub refuses or can't be reached, the tool says so in plain words (GitHub's error is logged, not shown) and nothing is counted; the draft stays, so the contributor can send it again.
- **Never filed twice:** when it is unsure whether GitHub took the issue (a timeout once the request was sent, or a 5xx), the place stays counted and the draft is marked pending. Each request's hidden block carries its draft's random key (`draft_key`, [Requests](requests.md)), and sending a pending draft again first lists the repository's recent issues for one the App's bot opened with that key: if it is there, it is recorded and counted, and the contributor gets its link; if not, the draft is filed on the place it already holds.
- **Plain text:** the contributor's note and credited name show in the issue as plain text: no formatting, links, autolinks, `#n` references or mentions (product `filing` 7, [Requests](requests.md)). A credited name can't be an email or web address.
- **Sign-in for MCP clients reuses the account page's Google callback**: the consent page sends a contributor who isn't signed in through `/contribute/signin` and back, and a new account by the account page, which keeps the way back. So Google needs no second redirect URI.
- The server logs no suggestion text and no addresses; it counts filings by kind and outcome ([Monitoring](monitoring.md)).
