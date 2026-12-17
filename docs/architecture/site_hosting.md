---
component: site_hosting
title: Site hosting
status: planned
milestone: one_site
serves:
  - labyrinthe::books::site
  - labyrinthe::books::site::signed_in
  - labyrinthe::books::site::editions
  - labyrinthe::books::suggestions::on_the_site
  - labyrinthe::books::chat::availability
---

# Site hosting

The web site moves from GitHub Pages to the homelab, beside the chat server, on **one origin**: `https://rules.christiffer.com/` serves the site, `/mcp` serves Rules in chat, and `/contribute/…` serves Suggestions. One origin is what all the gains come from. The contribute session cookie (`__Host-lc_session`, already `Path=/`) reaches every page, so the site can say who is signed in, and the suggest page can load the site's own `theme.css`, `site.css` and fonts without a third-party request ([Suggest page](suggest_page.md#departures-from-the-first-design)). With a server behind it, earlier editions can stay online too.

## Accepted trade-off
GitHub Pages is a free CDN that never goes down with the homelab. After this move, a homelab or uplink outage takes **reading the site** down along with chat and suggestions (product `site` 5, `chat::availability` 4). That is accepted while the service is unofficial. The PDFs stay attached to each GitHub release, so they are still there when the site isn't. When the service becomes official, the same images and manifests move to a hosted VPS or similar. Everything host-specific stays in [Deployment](deployment.md), this page and the homelab repository (Rules in chat principle 5).

## The site image
`ghcr.io/christiffer/labyrinthe-site`, a public package like the chat image, built by a new job in `release.yml` for full releases only:
- **Contents:** the latest release's site at `/`, and every earlier full release's site at `/vYY.MM.N/` (product `site::editions` 1–2). The job downloads the `site-<version>.zip` of each earlier full release from GitHub (they are already attached), so no state lives on the homelab. Earlier editions' PDFs are left out of the image: their PDF links point at that release's asset on GitHub (`<book>-<version>.pdf`), which keeps the image to roughly the size of one site per edition (to be measured; pruning editions is a later option if it grows). The latest edition keeps its PDFs in the site, as now.
- **Earlier editions' pages:** `scripts/site.sh` gains an `--edition-banner` input. A page built for `/vYY.MM.N/` carries a notice naming its edition and a link to `/<same path>#<same anchor>`. The link is checked against the latest edition's anchor list when the image is assembled, and dropped when the anchor is gone (product `site::editions` 3). Each edition keeps its own Pagefind index under its own path (rule 4).
- **Server:** a static file server (`static-web-server` or `nginx-unprivileged`, whichever is smaller), non-root, with a read-only root filesystem, no service-account token and no egress. It sets the site's headers, which Pages couldn't: a CSP (`script-src 'self'` plus the hash of the one inline Pagefind script in `books/site.typ`, or that script moved to a file), `X-Content-Type-Options`, `Referrer-Policy: same-origin`, and `Cache-Control` (below). HSTS is set at Cloudflare.
- **Tags:** `sha-<commit>-<edition>` and `latest`, followed by Argo CD Image Updater with the `digest` strategy, exactly as the chat image is ([Deployment](deployment.md#rolling-out-a-new-image)). The pull model holds: CI pushes images and never touches the cluster.

## Routing
One Traefik Ingress on `rules.christiffer.com`, on the `tunnel` entrypoint only, as now:

| Path | Backend |
| --- | --- |
| `/mcp` | chat server, `MODE=read` |
| `/contribute/`, `/.well-known/oauth-*` | chat server, `MODE=contribute` |
| everything else | site |

The site's paths (`index.html`, `<book>/…`, `chat.html`, `pagefind/`, `theme.css`, `/vYY.MM.N/…`) never clash with these. A test in `scripts/` checks that no built site path starts with `mcp` or `contribute`. Ingress backends can't cross namespaces, so the site's Deployment runs in the chat server's namespace, which is renamed `labyrinthe`. It gets 2 replicas, a PDB, the same Pod Security `restricted` and a NetworkPolicy allowing ingress from Traefik only. The rate-limit middleware for the site is per `Cf-Connecting-IP`, sized for browsing (pages plus assets).

`CHAT_URL` and `SUGGEST_URL` stay absolute repository variables, so a fork's or a local build's links still work. On the homelab build they point at the same origin.

## Caching
Cloudflare caches the site, never `/mcp` or `/contribute/` (a Cache Rule on the path, plus `Cache-Control: no-store` from the server on those paths):
- `/vYY.MM.N/…`: `public, max-age=31536000, immutable`. An edition never changes.
- `/…` (latest): HTML `max-age=300`, assets `max-age=86400`. A release then shows within minutes without CI needing a Cloudflare token, which keeps the pull model. Fonts and covers already have versioned names from `site.sh`.
- Pages are the same for every reader (product `site::signed_in` 5). Nothing personal is ever in a cached response.

## Signed in on every page
- **`GET /contribute/me`** (new, contribute mode): `{"name": …, "account": "/contribute/account", "signout": …}` for a signed-in contributor, `204` otherwise, with `Cache-Control: no-store` and the same-origin check the contribute pages already use. It reads the session and never creates one.
- **`/site.js`** (one small script, `defer`): calls `/contribute/me` once per page. When signed in, it fills a sign-in line in the sidebar's header with the credited name, an account link and sign out. When not, it shows "Sign in" linking to `/contribute/signin?next=<this path and hash>` (product `site::signed_in` 2–3). `next` already accepts same-origin paths only. Its check moves from "a `/contribute/` path" to "any path on this origin". Without the script, or with the server down, the line simply isn't there, and the page reads the same.
- **Sign out** is a `POST` with the CSRF token, from the account page or from a small form `/contribute/me` returns the token for.
- **"Suggest an edit"** links become same-origin (`/contribute/suggest?ref=…`), so a signed-in reader goes straight to the editor (rule 4). An inline editor on the page itself is possible later and not part of this milestone.

## Security: losing the second origin
Today the site and the contribute pages are separate origins, so nothing on the site can act with a contributor's session. On one origin, any script running on a site page could call `/contribute/` with the cookie. What keeps that safe:
- The site has no user-supplied content. Every page is built in CI from the repository, which only the committee merges into, and cmarker renders with raw HTML off.
- The CSP above allows no inline or third-party script on site pages, so an injection in built content can't run.
- The contribute side keeps its own defences unchanged: CSRF tokens on every form, `frame-ancestors 'none'`, the consent page for MCP clients, and the cookie's `HttpOnly`, `Secure` and `SameSite=Lax`.
- Pagefind's UI is the one third-party code on the site. It is pinned by the Devbox lock, served from the origin, and reviewed on upgrade.

## The old address
`christiffer.github.io/labyrinthe_books/` keeps a GitHub Pages deployment, but of a **redirect site** that `release.yml` builds from the page list: each page holds `<link rel="canonical">`, a `<meta http-equiv="refresh">` and a two-line script that keeps the `#anchor`. So shared links land on the same passage (product `site` 6). Pages can't send a real 301. The redirect site is deployed once at the switch and again only if pages are added before the old address is retired.

## Switching over
The site switches **first**, before the Club's formal agreement for chat. `rules.christiffer.com` becomes public for the site alone, and `/mcp` and `/contribute/` stay closed until their own switches are set.
- **Routes follow the switches.** The homelab's Ingress for the hostname starts with the site's route only. The `/mcp` route is added when Rules in chat goes public (`CHAT_URL`), and the `/contribute/` and `/.well-known/oauth-*` routes when Suggestions does (`SUGGEST_URL`). Until then those paths fall through to the site, which answers 404. A closed service is unreachable from outside, not just unlinked, so the agreement still gates chat (product `chat` 5).
- The chat server's own test hostname, or `kubectl port-forward`, is how it is tried before then, as it is today.

The order:
1. Build and push the site image. Deploy it to the namespace, and check it over the tunnel with a test hostname.
2. In the homelab repository, the hostname's Ingress gets the site route only. Turn on the Cloudflare Cache Rules, then set `public: true` and apply the DNS record.
3. Deploy the redirect site to Pages. Point the README, the release notes' links and `site_url` in the rules index at the new address.
4. Remove the `pages` job's real-site upload from `release.yml`.
5. Later, at each service's going-public step: add its routes, then set its repository variable.

Rolling back is redeploying the real site to Pages, which keeps working the whole time (step 4 is last).

## Monitoring
The external probe ([Monitoring](monitoring.md)) gains one check: `GET /` and one chapter page return 200 with the expected edition in the page. It reports to the same issue. The site has no availability target of its own. The [Speed](../product/books/site/speed.md) indicator is unchanged, and serving from Cloudflare's cache should keep it.

## Local
`devbox run local` serves the site (`:1414`) and Suggestions (`:8001`) on separate origins. It gains a small reverse proxy on `:1414` with the same routing table, so the signed-in line and same-origin suggest links can be tried locally against the test mode.

## Open questions
- **Pre-releases and pull-request previews** at `/preview/…`, behind the committee's GitHub sign-in: possible on this host, but left for a later milestone.
