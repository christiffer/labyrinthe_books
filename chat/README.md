# Chat server

Rules in chat (#505): a read-only, public [MCP](https://modelcontextprotocol.io) server that lets players' chat assistants look the rules up in the rulebooks. It answers from the **rules index** (`scripts/rules-index.sh`, #504), the latest release's every entry as printed. The design is `docs/architecture/chat_server.md`; the product, `docs/product/books/chat/`. A second mode, `MODE=contribute` (#561), serves contributors' accounts instead (see [Modes](#modes)).

Python 3.12 with the MCP Python SDK (`MCPServer`, stateless Streamable HTTP with JSON responses), served by uvicorn. Its tools are pinned in a Devbox project of its own, `chat/devbox.json` (Python and uv), so the books' CI doesn't install them, and its dependencies in `uv.lock`.

- `src/labyrinthe_chat/index.py`: the index in memory: entries by ref, alias or title, nearest titles, a BM25 search and an entry's full text with its sub-entries, a part at a time when it is long.
- `src/labyrinthe_chat/server.py`: the tools (`list_books`, `table_of_contents`, `search`, `read_entry`, `references_to`, `glossary`, all read-only) and the instructions every assistant gets, the glossary included.
- `src/labyrinthe_chat/app.py`: the web app: `/mcp` behind `McpGate` (Host and Origin checks, the concurrency cap, the tool-call metrics), and, on an internal port of its own (`health.py`, `METRICS_PORT`), `/healthz`, `/readyz` (the edition served) and Prometheus metrics: never on the app's port, which the ingress routes to; `MODE=contribute` serves the contribute app instead.
- `src/labyrinthe_chat/contribute/`: the contribute mode (#561, `docs/architecture/contributing.md`), imported only when `MODE=contribute`:
  - `db.py`: the SQLite database (WAL, one writer) and its migrations, a list counted in `user_version`: a schema change is a new migration appended to it;
  - `accounts.py`: accounts, the credited name, the terms, closing, suspension, browser sessions (stored hashed) and the limits (`reserve`, `filed`, `release`);
  - `auth.py`: Google sign-in through OpenID Connect (code flow with PKCE, state and nonce; the ID token checked against Google's keys: signature, issuer, audience, expiry, nonce, verified email) and GitHub OAuth for the admin page;
  - `oauth.py`: the authorization server for MCP clients (#563): the MCP SDK's handlers mounted under `/contribute/oauth/`, dynamic client registration, codes, tokens (stored hashed), and the provider behind them;
  - `tools.py`: the contributor's MCP tools on `/contribute/mcp`, beside the reading tools, and the agreement (elicitation, or a confirm link);
  - `drafting.py`: drafting a suggestion (`Checker.apply`, written up as a request) or a problem report, the one path for the MCP tools and the suggest page;
  - `filing.py`: drafts (in memory, an hour, per account) and `Filer`, which writes the request (`requests.py`), gates it (`accounts.reserve`), files it and counts the outcome;
  - `github.py`: the filing GitHub App's client: a JWT for an installation token (cached), then the issue;
  - `web.py`: the app (the MCP endpoint, the authorization server and the pages together) and the pages, server-rendered HTML with no request to another site and no script but the suggest page's;
  - `suggest.py`: the suggest page (#564), the editor the site's "Suggest an edit" links open, with its one script and stylesheet;
  - `dev.py`: the test mode (`DEV_NO_AUTH=1`, [Running a test version locally](#running-a-test-version-locally)): the loopback checks, the dry-run filer that writes requests to files, and the pages' banner;
  - `preview.py`: the suggest page's preview, a part's Markdown as HTML by the books' rules (bold, italics, breaks, escapes; links, runes and shared-text lines as they read), every character escaped, in linear time;
  - `terms.md`: the contribution terms, a **draft** until The Labyrinthe Club agrees their wording (#568).
- `src/labyrinthe_chat/checks.py`: Suggestions (#562): a draft's checks before it can be sent, for the contributor's MCP tools and the suggest page (`docs/architecture/suggestion_checks.md`). Pure: no network, no database. It reads the index's source map (`sources.json`) and sources (`sources/`, #559). See [Suggestion checks](#suggestion-checks).
- `src/labyrinthe_chat/metrics.py`: tool calls by tool and outcome, their duration, and the edition served. No arguments or addresses are recorded.
- `src/labyrinthe_chat/requests.py`: the request format (#560, `docs/architecture/requests.md`): a suggestion or problem report as an issue's title, labels (the kind and `book: <book>` for each book) and body, readable (passage, credit, edition, a diff of each change, the checks' warnings, the note) with the same data in a hidden, versioned `labyrinthe-request` JSON block, which `parse` reads back for Take-up. Standard library only. Nothing a contributor writes can close the block, leave the diff's fence, hide text or mention anyone; the readable diff (then the note) is cut to keep the body within GitHub's limit, never the data, and a request whose data alone is too big is refused. It holds a chosen name for credit, never an address.
- `dev.sh`: `devbox run --config chat dev`, the contribute mode's test mode on `http://localhost:8001` (below).
- `tests/`: pytest against `tests/fixtures/index/`, a small made-up index, with made-up sources (`sources.json`, `sources/`) for the suggestion checks, one test per message, and for the contribute mode a fake OpenID Connect provider and a fake GitHub (`test_contribute.py`; with the GitHub App's API, `test_contribute_mcp.py`, which drives the OAuth flow and the tools as an assistant would, and `test_suggest_page.py`, the suggest page as a browser uses it), with made-up people. The rules' text is the Club's and stays out of this folder, which is code (GPL-3.0-or-later).
- `deploy/`: its Kubernetes manifests (Kustomize) for the homelab cluster, which Argo CD syncs from here (#507, `docs/architecture/deployment.md`):
  - namespace (Pod Security restricted);
  - Deployment: 2 replicas spread over nodes, non-root, read-only root filesystem, `MAX_CONCURRENT_REQUESTS` 32 per pod. The image is public on GHCR, so it needs no pull secret;
  - PodDisruptionBudget and Service;
  - the Traefik rate limit, 20 requests a second and bursts of 200 per `Cf-Connecting-IP` (high, since a vendor's assistants share a few egress addresses; the server's concurrency cap protects the host). The header is trusted only because the homelab serves the app's Ingress on a Traefik entrypoint that only cloudflared can reach;
  - NetworkPolicy: only Traefik and Prometheus in, nothing out;
  - ServiceMonitor, and the PrometheusRule with the availability indicator and its burn-rate alerts (the 28-day figure is the probe's monthly report, since Prometheus keeps 10 days);
  - the contribute mode (#566, the `*-contribute*` files): a Deployment with `MODE=contribute`, 1 replica and strategy `Recreate` (SQLite has one writer), non-root, read-only root filesystem with `/data` (a 1 Gi `local-path` claim, the database) and `/tmp` writable; its secrets from the Secret `labyrinthe-contribute`, which the homelab creates (keys in `docs/architecture/suggestions_runbook.md` §3), the filing App's key mounted as a file; its Service; a Traefik IngressRoute sending `/contribute` and the OAuth metadata (`/.well-known/oauth-*`) on the `tunnel` entrypoint to it, with rate limits per path (reading's for what assistants call, 1 a second for the pages, 5 a second for the suggest page's live preview, 10 a minute for client registration, and 10 a minute for what files a request: the confirm page, Send and Report), and a plain page saying when to retry for a browser's 429 (`/contribute/too-many`); a NetworkPolicy giving it DNS and HTTPS out; a nightly backup CronJob (SQLite's online backup to a second claim, owner-only files, 14 days kept, whose storage is the homelab's choice); a ServiceMonitor and a PrometheusRule (filings failing, the day's total past 80% of its cap, a backup over two days old; unit-tested with promtool, `tests/alerts/`, run by `tests/test_alerts.py` when promtool is installed, as in this Devbox project). `deploy/manual/restore-contribute.yaml` is a Job run by hand to restore a backup (it refuses while the database is open, keeps the one it replaces, drops sessions and OAuth tokens, and re-applies closures and suspensions since the copy); it isn't synced. `tests/test_deploy_jobs.py` runs both jobs' scripts.

  `devbox run --config chat deploy-check` builds them and validates them with kubeconform.
- `Dockerfile`: the image, with an index built in (a build context named `index`), non-root, for a read-only root filesystem. CI publishes it to `ghcr.io/christiffer/labyrinthe-chat` (`.github/workflows/chat-image.yml`): `latest` is main's code with the latest full release's index. The package is public (set so by hand after its first push), and the homelab pulls it anonymously.

```sh
devbox run --config chat test                 # the tests
devbox run --config chat deploy-check         # validate deploy/ (kustomize, kubeconform)
devbox run rules-index                        # build an index (repository root) -> build/index/
INDEX_DIR=$PWD/build/index METRICS_PORT=0 devbox run --config chat serve   # http://localhost:8000/mcp
docker build --build-context index=build/index -t labyrinthe-chat chat/
```

In contribute mode, locally (a Google OAuth client of type "Web application" with the redirect URI `http://localhost:8000/contribute/oauth/google/callback`):

```sh
MODE=contribute INDEX_DIR=$PWD/build/index METRICS_PORT=0 DB_PATH=$PWD/build/contribute.sqlite \
  PUBLIC_URL=http://localhost:8000 COOKIE_SECURE=0 SESSION_SECRET=$(openssl rand -hex 32) \
  GOOGLE_CLIENT_ID=… GOOGLE_CLIENT_SECRET=… GITHUB_CLIENT_ID=… GITHUB_CLIENT_SECRET=… \
  devbox run --config chat serve      # http://localhost:8000/contribute/account
```

Try it with the MCP Inspector (`npx @modelcontextprotocol/inspector`, transport "Streamable HTTP", URL `http://localhost:8000/mcp`, or `http://localhost:8000/contribute/mcp` in contribute mode, which signs in through the Inspector's OAuth flow). Without the GitHub App's variables, contribute mode drafts but says filing isn't set up.

## Running a test version locally

To try contributing without Google, GitHub or any keys, run the contribute mode in its **test mode** (`DEV_NO_AUTH=1`, `contribute/dev.py`).

For everything at once, run `devbox run local` from the repository root (`scripts/local.sh`; `--no-build` serves what is already built). It serves:
- the site at http://localhost:1414, with its "Suggest an edit" links and chat page;
- Rules in chat at http://localhost:8000/mcp;
- this test mode at http://localhost:8001.

Ctrl-C stops them all. To run the test mode on its own:

```sh
devbox run --config chat dev                # http://localhost:8001/contribute/account
devbox run --config chat dev build/index    # a given index (default: build/index/ if built, else the tests' fixture index)
```

It serves `http://localhost:8001` (`PORT` to change it), listening on 127.0.0.1 only, with its database and filed requests in `build/dev-data/` (`DATA_DIR`; delete it to start afresh). In test mode:

- **Sign-in:** `/contribute/signin` is a local form, "Sign in as" any email-like name (default `dev@localhost`), with an optional credited name and the terms, then back to where you were. The admin page takes any signed-in session.
- **MCP:** `/contribute/mcp` needs no OAuth: a request without a token acts as `dev@localhost` ("Test Contributor", the current terms agreed), so it can send at once. In-chat agreement is asked of any client that can; otherwise the confirm link works with a browser signed in as `dev@localhost`.
- **Filing:** nothing reaches GitHub. Each request is written to `build/dev-data/filed/<n>.md` (title, labels, body), the log says where, and its link is `http://localhost:8001/contribute/dev/filed/<n>`. With the filing App's variables set it files for real, and says so in the log and on every page.
- Drafts of the terms are accepted (`ALLOW_DRAFT_TERMS` implied). Its `SESSION_SECRET` is made once and kept in `DATA_DIR` (`session-secret`), so a restart keeps you signed in and pages left open still work.
- **One address:** open it at `http://localhost:8001`, the address it prints, not the `127.0.0.1` one uvicorn logs: a page there is sent to `localhost`, since its forms accept only their own address.
- **Safety:** it refuses to start unless `PUBLIC_URL` is `http(s)://localhost`, `127.0.0.1` or `[::1]` (any port) and `HOST` is a loopback address; it logs a loud warning at start; every page shows a red "Test mode" banner; and the MCP server's instructions say it is a test server. `deploy/` never sets it (a test checks).

Beside it, read mode on port 8000:

```sh
HOST=127.0.0.1 INDEX_DIR=$PWD/build/index METRICS_PORT=0 devbox run --config chat serve   # http://localhost:8000/mcp
```

The site's "Suggest an edit" links, pointed at it (with an index built from the same books, `devbox run rules-index`, so that their refs resolve):

```sh
SUGGEST_URL=http://localhost:8001/contribute/suggest devbox run site --serve   # http://localhost:1414
```

An assistant, with no sign-in: Claude Code `claude mcp add --transport http labyrinthe-test http://localhost:8001/contribute/mcp`; Claude Desktop, a custom connector at `http://localhost:8001/contribute/mcp`; or the MCP Inspector at that URL.

## Environment

- `INDEX_DIR`: the rules index (default `/srv/index`).
- `PORT`: the app's port (8000). `METRICS_PORT`: the metrics port (9090; 0 for none).
- `ALLOWED_HOSTS`: comma-separated Host headers `/mcp` accepts; others get a 421. Default: any. A name matches with any port or none (`rules.example.org` matches `rules.example.org:443`), `name:*` any port, `name:port` that port only, `*` anything.
- `ALLOWED_ORIGINS`: comma-separated Origin headers `/mcp` accepts; others get a 403. Default: any. `https://claude.ai`, or `http://localhost:*` for any port. A request without an Origin is always accepted.
- `MAX_CONCURRENT_REQUESTS`: requests to `/mcp` served at once (default 32). Past it, a request is answered at once with a 503 and `Retry-After: 1`, rather than queued. The chat vendors' connectors reach the server from a few egress addresses, so the ingress's per-address rate limit is high, and this cap is what protects the host.

The server is public and read-only, so by default it checks neither Host nor Origin: behind Cloudflare and Traefik the Host is the public name, and on a developer's machine `127.0.0.1` or `localhost`, and both work unset. DNS-rebinding protection only matters for a server on a private network; to pin the public name, set `ALLOWED_HOSTS=rules.example.org` and leave `ALLOWED_ORIGINS` unset (or list the chat apps' origins), since assistants in a browser send their own Origin.

## Modes

`MODE` picks what the server is (`docs/architecture/contributing.md`): the same image runs as either.

- **`read`** (default): the public, read-only `/mcp` above. No accounts, no database, no egress; none of the contribute code is imported.
- **`contribute`**: contributors' accounts and the committee's admin page, with the SQLite database. One replica (one writer). It serves the same index (`/readyz` needs it and the database).

| Path (contribute mode) | What |
| --- | --- |
| `GET /contribute/account` | The account page: sign in, choose or change the credited name, agree the terms, sign out, close the account. A first sign-in, or an account without a name or the current terms, comes here first. |
| `GET /contribute/signin?next=…` | Starts Google sign-in; `next` (a page under `/contribute/`) is where a ready account returns to. |
| `GET /contribute/oauth/google/callback` | Google's redirect URI. |
| `POST /contribute/account/name`, `…/terms`, `…/close`, `/contribute/signout` | The account page's forms. |
| `GET /contribute/admin` | The rules committee's page: every account with its name, email address, creation, requests in the last 24 hours and suspension; suspend with a reason, lift. |
| `GET /contribute/admin/signin`, `/contribute/admin/callback` | GitHub sign-in (redirect URI `<PUBLIC_URL>/contribute/admin/callback`). Admitted when GitHub says the user can push to, maintain or administer `REPO`, asked with their token at each sign-in; the token isn't kept. |
| `POST /contribute/admin/suspend`, `…/lift`, `…/signout` | The admin page's forms. |
| `POST /contribute/mcp` | The contributor's MCP endpoint (#563): stateless Streamable HTTP like `/mcp`, an access token required (a 401 names the metadata below). |
| `GET /.well-known/oauth-protected-resource/contribute/mcp` | Its protected resource metadata (RFC 9728): the resource and the issuer `<PUBLIC_URL>/contribute`. |
| `GET /.well-known/oauth-authorization-server/contribute` | The authorization server's metadata (RFC 8414), also at `/.well-known/oauth-authorization-server` for older clients. |
| `GET /contribute/oauth/authorize`, `POST …/token`, `…/register`, `…/revoke` | The authorization server: the SDK's handlers. |
| `GET`, `POST /contribute/oauth/consent` | The consent page every authorization shows: the client's name and the host it returns to; Approve or Deny. Signs in with Google first if need be. |
| `GET`, `POST /contribute/confirm/<draft>` | Sends a draft from a chat whose client can't ask: the same draft, and a Send button. |
| `GET /contribute/suggest?ref=<book>:<id>&edition=<version>` | The suggest page (`docs/architecture/suggest_page.md`): signs in first; the passage's editable parts, each in a box with a preview, Check (the diff, the errors and what is pointed out) and Send; Report a problem, the only choice for a passage set into a layout. Notes another edition, and a suspended, unready, limited or not-yet-open account. |
| `POST /contribute/suggest/check`, `…/report`, `…/send` | Its forms: drafts the suggestion or report (as the MCP tools do), shows it with Send, and files that draft (`Filer.file`), showing the issue's link. |
| `POST /contribute/suggest/preview` | The previews and checks as the contributor types (JSON, for the script); keeps no draft. |
| `GET /contribute/suggest.js`, `/contribute/suggest.css` | The page's one script (Bold and Italic, the live preview) and its styles. |
| `GET /healthz`, `/readyz` (internal port) | As in read mode; `/readyz` also says whether the database answers. |

- **Accounts:** the first Google sign-in creates one, keeping Google's subject id and the email address (updated at each sign-in), never a password. The credited name is 2 to 40 characters, not an email address, without control or invisible characters, and unique ignoring case. Closing an account deletes its row and sessions; its `sent` rows keep their issue numbers, unattributed. A suspended account, or one that sent in the last 24 hours, leaves an anonymous marker (`closed`: an HMAC of provider and subject keyed from `SESSION_SECRET`, the suspension and those sends, no email or name); the same person's next sign-in takes it over, so closing ends neither.
- **Sessions:** a random token in a cookie (`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`; `__Host-lc_session` and `__Host-lc_admin`, which no other subdomain can set), stored as its SHA-256 only. Account ids are never reused, so an old cookie can't open someone else's account. A contributor's lasts 30 days, the committee's an hour: GitHub access is checked at sign-in only. The sign-in flow's state, nonce and PKCE verifier travel in a cookie signed with `SESSION_SECRET` that lasts 10 minutes.
- **CSRF:** every POST carries a token derived from its session (HMAC with `SESSION_SECRET`), and is refused with a 403 when it lacks it, or its `Origin` isn't `PUBLIC_URL`, or `Sec-Fetch-Site` says another site sent it.
- **Pages:** `Content-Security-Policy: default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'`, `Referrer-Policy: same-origin` (not `no-referrer`, under which a browser sends `Origin: null` with a form and every form would be refused), `Cache-Control: no-store`. The suggest page's editor adds `script-src 'self'; connect-src 'self'` for its own script; its forms take up to 256 KB (every part's wording), the others 16 KB.
- **MCP sign-in** (`oauth.py`, #563): the server is the authorization server and the resource server. A client registers itself (redirect URIs `https`, or `http` on a loopback address), sends the contributor to `/contribute/oauth/authorize` with PKCE (S256) and the resource `<PUBLIC_URL>/contribute/mcp`, which seals the request into the consent page's address (10 minutes). The consent page signs them in with Google (the same callback as the account page, so no other redirect URI) and, for a new account, goes by the account page, which keeps the way back. Approving gives a code bound to the client, the redirect URI, the PKCE challenge and the account, for five minutes and one use: a second use, even at the same moment, revokes what the first gave. Access tokens last an hour and refresh tokens 30 days, bound to the resource (RFC 8707); a refresh rotates the pair, keeping the old refresh token marked used, and presenting it again revokes the grant, as revoking either token does. Client secrets, codes and tokens are stored as SHA-256 hashes; closing an account deletes its codes and tokens. Registration takes a 16 KB body, refuses `jwks` and `jwks_uri`, and stores only the redirect URIs (10 at most, 2,000 characters each), the name (cut to 80), the auth method, grant and response types and scope. Clients with no code an hour after registering, or whose tokens have all expired, are forgotten at the next registration; past 500 unused clients, registering answers 503. The consent page leads with the host the client returns to and gives its name as one it chose itself. The consent page's CSP allows its form to redirect to the client's origin only (`form-action 'self' <origin>`), and `frame-ancestors 'none'`.
- **Tools** (`/contribute/mcp`): the reading tools, and
  - `editable_parts(ref)`: the entry's parts (number, label, id, current wording, whether its heading can be renamed), or that it is set in the layout and can only be reported;
  - `draft_suggestion(ref, changes: [{part, text?, heading?}], note?)`: runs `Checker.apply`, keeps the draft for an hour, and returns the diff, the warnings, the errors and a `draft_id`;
  - `draft_report(ref, description, also?)`: the same for a problem report; `also` names more passages it is about (two books that disagree);
  - `send_suggestion(draft_id)`, `send_report(draft_id)`: ask the contributor, then file (below);
  - `my_account()`: the credited name, the terms, the day's count and limit, and the links of the requests sent.

  A suspended account can read, list parts and see its account; the drafting and sending tools refuse with the reason. Drafts are bound to the account that drafted them; each keeps its 20 latest, the server 5,000.
- **Agreement:** `send_*` asks the contributor itself. An elicitation's answer comes from the client, and anyone can register a client named "Claude", so it is trusted only from a client whose redirect URIs are all `https` on a host of `TRUSTED_CLIENT_HOSTS` (or a subdomain of one); every other client gets the confirm link. Where the client is trusted, declared form elicitation and can be asked during the call (protocol 2026-07-28, whose input-required round trip works on a stateless server; or a connection that can send requests mid-call), it asks with the draft and a yes/no, and only yes files it. Otherwise (a stateless connection on an older protocol, or no elicitation) it files nothing and returns `/contribute/confirm/<draft>`, which shows the same draft to the same account, signed in, and files it with a CSRF-protected form. The question's state between the two rounds is sealed with a key from `SESSION_SECRET` and bound to the token's account. It isn't asked when the send would be refused anyway (suspended, failed checks, no name or terms, over a limit).
- **Filing** (`filing.py`, `github.py`): the request is written by `requests.render` (credit: the name chosen now; edition and commit: the index's manifest; books: those that print the changed parts, or for a report the entry's), `accounts.reserve` checks and counts it, and the GitHub App files the issue with its title, body and labels; `filed` records it and the draft goes. If GitHub refuses or can't be reached, `release` gives the place back: nothing is counted and the draft stays. If it is unsure whether GitHub took it (a timeout once sent, a 5xx), the place stays counted and the draft pending: the next send first lists the repository's recent issues for the App bot's one holding the draft's key (`draft_key` in the hidden block), and counts that one if it is there, so a draft is never filed twice. The contributor is told in plain words; GitHub's errors are logged. The note and the credited name show in the issue as plain text (`requests.py`). The App's installation token is cached until five minutes before it expires, and fetched again once on a 401. The labels `suggestion` and `problem report` must exist in the repository (the `book:` labels do).
- **Sending** (`accounts.reserve`): the one gate before filing. It refuses an account without a name or the current terms, everyone while `terms.md` is a draft (unless `ALLOW_DRAFT_TERMS=1`, and then everyone but the accounts `DRAFT_TERMS_ACCOUNTS` names, if it is set), a suspended account with its reason, and past 20 suggestions and reports per account in any 24 hours (3 in an account's first week) or `MAX_REQUESTS_PER_DAY` from everyone (closed accounts' included), with the time the next one frees up. It checks and counts in one transaction, so two sends at once can't both take the last place; `filed` records the issue, `release` gives the place back when GitHub refuses.
- **Logs:** account ids, issue numbers and the committee's GitHub logins, never email addresses, names or a request's text.
- **Metrics** (contribute mode): the tool-call metrics as in read mode, for `/contribute/mcp`; `chat_requests_filed_total{kind, outcome}`, each try at filing, `kind` `suggestion` or `problem`, `outcome` `ok`, `github_error`, `limited`, `suspended`, `not_ready` (no name, terms not agreed, or contributing not open), `checks_failed` or `not_agreed`; `chat_requests_day_total`, everyone's requests in the last 24 hours, read from the database at each scrape, against `chat_requests_day_limit` (`MAX_REQUESTS_PER_DAY`).

### Environment (contribute mode)

- `PUBLIC_URL` (needed): the server's public address, like `https://rules.example.org`: the redirect URIs and the `Origin` POSTs must carry.
- `SESSION_SECRET` (needed, 32 characters or more): signs the sign-in flow and the CSRF tokens. Changing it ends sign-ins in progress, not sessions.
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` (needed): the Google OAuth client.
- `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`: the GitHub OAuth app for the admin page (without them, the admin page says it isn't configured). `REPO`: the repository whose writers are the committee (default `christiffer/labyrinthe_books`).
- `DB_PATH`: the database (default `/data/contribute.sqlite`).
- `ALLOW_DRAFT_TERMS`: `1` to take suggestions while `terms.md` starts with "DRAFT" (the committee's smoke test only).
- `DRAFT_TERMS_ACCOUNTS`: with `ALLOW_DRAFT_TERMS=1`, the email addresses (comma-separated, any case) of the only accounts that may send under the draft terms; unset, any account may. The Deployment takes it from the Secret, so no address is in git. The terms' version is `TERMS_VERSION` in `web.py`, changed with `terms.md`: a new one asks every contributor to agree again.
- `MAX_REQUESTS_PER_DAY`: requests from everyone per rolling 24 hours (default 200).
- `COOKIE_SECURE`: `0` to drop `Secure` and the `__Host-` prefix, for `http://localhost` only (an `http` `PUBLIC_URL` needs it).
- `GITHUB_APP_ID`, `GITHUB_APP_INSTALLATION_ID`, and `GITHUB_APP_PRIVATE_KEY` (the PEM; `\n` escapes are read as line breaks) or `GITHUB_APP_PRIVATE_KEY_PATH` (a file, e.g. a mounted Secret): the filing App "Labyrinthe suggestions" (Issues: read and write), all three or none. Without them, drafting works and sending says filing isn't set up. A key that can't sign stops the server at start.
- `TRUSTED_CLIENT_HOSTS`: the hosts of the assistants whose agreement in the chat is trusted, comma-separated, each with its subdomains (default `claude.ai,claude.com,chatgpt.com`; empty: none, so every send gets the confirm link).
- `INDEX_DIR`, `PORT`, `METRICS_PORT` as in read mode. `HOST`: the address to listen on (default `0.0.0.0`).
- `DEV_NO_AUTH`: `1` for the test mode ([Running a test version locally](#running-a-test-version-locally)): none of the above needed but `PUBLIC_URL`, which must be on localhost. `DATA_DIR`: its database and filed requests (default: a new temporary folder; `dev.sh` uses `build/dev-data/`). Never in production.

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
