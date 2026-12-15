---
component: deployment
title: Deployment
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat::availability
  - labyrinthe::books::chat::freshness
  - labyrinthe::books::chat::fair_use
  - labyrinthe::books::chat::connecting
---

# Deployment

The [chat server](chat_server.md) runs on the homelab Kubernetes cluster (k3s), for now. Everything homelab-specific is in this page, in `chat/deploy/` and in the homelab repository, so a move to another host later changes only them.

## Pull, not push
CI only pushes images to GHCR ([Index publishing](index_publishing.md)). The homelab's Argo CD syncs `chat/deploy/` from GitHub (anonymously, since the repository is public), and its Image Updater notices new images. So:
- the cluster needs no inbound access from GitHub;
- GitHub holds no cluster credentials, and the homelab holds none for GitHub: the repository and the image are both public;
- a homelab outage doesn't fail the books' CI.

The image's package is **public**, like the repository, the site and the PDFs, which publish the same rules: the kubelet and Image Updater pull it anonymously. GHCR makes a new package private, so its visibility is set to public once, by hand, after the first push.

## Rolling out a new image
**Argo CD Image Updater**, installed in the homelab for this (and available to its other apps). CI pushes `sha-<code commit>-<edition>` and moves `latest` ([Index publishing](index_publishing.md)). Image Updater follows `latest` with the **`digest`** strategy: when the digest behind `latest` changes, it sets the Application's image to `ghcr.io/christiffer/labyrinthe-chat:latest@sha256:…`, and Argo CD rolls it out.
- **Write-back `argocd`**: it changes the Application in the cluster, not git. It needs no credential for this repository, and CI makes no commits.
- The root app's self-heal would revert that change, so the `labyrinthe-chat` Application is listed in the root app's `ignoreDifferences` for `/spec/source/kustomize/images`.
- The image registry is polled every 2 minutes (Image Updater's default), so a release is served a few minutes after its image is pushed.
- The version being served is visible in Argo CD, on `/readyz` (internal port) and in `list_books`, and the probe checks it ([Monitoring](monitoring.md)). Rolling back means pointing `latest` at the previous image (re-tagging the previous `sha-<code commit>-<edition>`), or pausing the updater and setting the image by hand.

## Split between the two repositories

**In this repository, `chat/deploy/`** (Kustomize; modelled on the homelab's `apps/headlamp/`):
- `namespace.yaml`: `labyrinthe-chat`, with Pod Security `restricted` (`warn`/`audit`, as the homelab does, and `enforce`, since the server needs nothing more).
- `deployment.yaml`: 2 replicas, label `app: labyrinthe-chat`, non-root, read-only root filesystem, no service-account token, and no pull secret (the image is public). Requests 100m CPU / 256 Mi, limit 512 Mi (to be measured). It uses `RollingUpdate` with `maxUnavailable: 0` and the `/readyz` readiness probe (on the internal port, beside the metrics, which the ingress never routes to), so a bad image never replaces a working one. Replicas are spread across nodes.
- `pdb.yaml`: `minAvailable: 1`. It is new to the homelab (no app has one), but it is what keeps lookups up through node drains, which the availability target relies on.
- `service.yaml`: ClusterIP, with the app port and a `metrics` port.
- `middleware.yaml`: a Traefik `Middleware` with `rateLimit` (`average: 20`, `period: 1s`, `burst: 200`). It is high because players' assistants reach the server from their vendor's few egress addresses, so many players share one client address; it only stops one source from taking the whole server, and the server's cap on requests in flight (`MAX_CONCURRENT_REQUESTS`, 503 beyond it) protects the host. It is keyed on **`sourceCriterion.requestHeaderName: Cf-Connecting-IP`**: every request reaches Traefik from a cloudflared pod, so the default key would put all players in one bucket. The header can be trusted only because the route can be reached only through cloudflared (below).
- `servicemonitor.yaml`: the `metrics` port, with label `release: kube-prometheus-stack`. `prometheusrule.yaml` holds the availability recording rules and burn-rate alerts, with the same label (see [Monitoring](monitoring.md)).
- `networkpolicy.yaml`: default-deny, plus ingress from Traefik (`kube-system`, `app.kubernetes.io/name: traefik`) on the app port and from the `monitoring` namespace on the metrics port. It allows no egress at all, not even DNS, since the server looks nothing up. Ports are the container ports, since policies match after DNAT.
- `kustomization.yaml`: the above, and `images:` naming `ghcr.io/christiffer/labyrinthe-chat:latest` (Image Updater adds the digest).

**In the homelab repository** (its pull requests 904 and 905, on the homelab's Forgejo):
- **Argo CD Image Updater** v1.x, installed with Argo CD from its upstream `install.yaml` (`kubernetes/apps/argocd/`), in the `argocd` namespace, whose existing egress on 443 reaches GHCR. `argocd-apps/image-updater-labyrinthe-chat.yaml` is its `ImageUpdater` for this app: image `ghcr.io/christiffer/labyrinthe-chat:latest`, strategy `digest`, write-back `argocd`; the package is public, so it needs no registry credential.
- `argocd-apps/labyrinthe-chat-server.yaml`: a plain Argo CD `Application` (the ApplicationSet only takes the homelab's own repository) with `repoURL: https://github.com/christiffer/labyrinthe_books.git`, `targetRevision: main`, `path: chat/deploy`, automated prune and self-heal, and `ServerSideApply`.
- `ignoreDifferences` on the root app for that Application's `.spec.source.kustomize`, with `RespectIgnoreDifferences`, so self-heal and syncs keep Image Updater's digest.
- A `network.yaml` entry, `labyrinthe-chat` (hostname `rules`, `public: false` until the formal agreement). Its `managed_by: external` (new) makes the generator write only the Ingress (`kubernetes/apps/labyrinthe-chat/`, an ApplicationSet entry), since the Service is here. The Ingress names the rate-limit middleware and the entrypoint `tunnel` only.
- **The `tunnel` entrypoint:** a Traefik port (8090) that isn't on the LoadBalancer, reached through a ClusterIP Service `traefik-tunnel`. cloudflared sends `rules.christiffer.com` there, so no one on the LAN can reach the route with a made-up `Cf-Connecting-IP`.
- Going public is then `public: true` in `network.yaml` and a `tofu apply` for the proxied DNS record.

## Exposure and TLS
Through the existing **Cloudflare Tunnel**: player's assistant → Cloudflare (TLS, DDoS protection) → cloudflared → Traefik (an HTTP entrypoint only cloudflared can reach) → the server. TLS ends at Cloudflare's edge, as for the homelab's other public services, so the server needs no certificate. The hostname is **`rules.christiffer.com`**, one level under `christiffer.com`, which Cloudflare's Universal SSL covers. It moves to a domain of the Club's later: a second hostname on the same tunnel, with the old one kept as an alias so connected assistants keep working. It is proxied, so the home IP isn't exposed.

Cloudflare's own rate limiting or WAF rules could later move the fair-use limits to the edge. The Traefik middleware is enough to start.

## Notes
- Alertmanager in the homelab has no receivers yet, so the burn-rate alerts are recorded but page nobody. The external probe's issues (see [Monitoring](monitoring.md)) are what actually notifies.
- Argo CD already has egress to github.com on 443.

## Contributing
*Planned in Suggestions.* The [contribute mode](contributing.md) of the same image runs beside the reading Deployment, in the same namespace, from `chat/deploy/`:
- `deployment-contribute.yaml`: **1 replica** with `MODE=contribute` and the `Recreate` strategy, since SQLite allows one writer. Same security context; the root filesystem stays read-only, and `/data` (the volume) and `/tmp` (an `emptyDir`, SQLite's temporary files) are writable. No PodDisruptionBudget: with one replica it would block every drain. A short outage at each rollout is acceptable: contributing isn't covered by the availability target, and reading is a separate Deployment. `PUBLIC_URL`, `MAX_REQUESTS_PER_DAY` (200) and `ALLOW_DRAFT_TERMS` (`0`; with `1`, only the accounts the Secret's optional `DRAFT_TERMS_ACCOUNTS` names may send under draft terms) are set there; Argo CD's self-heal reverts a `kubectl set env`, so they change in a pull request.
- `service-contribute.yaml`: its ClusterIP Service, label `app: labyrinthe-contribute`, so reading's Service never selects it.
- `pvc-contribute.yaml`: `labyrinthe-contribute-data`, 1 Gi on the cluster's default storage class (k3s `local-path`), for `/data/contribute.sqlite`. It is a directory on one node, so the pod stays there.
- **Backups:** `cronjob-contribute-backup.yaml` runs SQLite's online backup every night at 03:17 UTC, with the image's own Python (`sqlite3.Connection.backup`, the API the shell's `.backup` uses; the image has no `sqlite3` command), to `labyrinthe-contribute-backup` (`pvc-contribute-backup.yaml`), keeping the newest 14 dated copies and none 14 days old or more (the product's privacy rule 5 promises a closed account's details are gone from the backups within 14 days; an off-node copy keeps no more). Each copy is integrity-checked, made a single file (journal mode `DELETE`) and readable by its owner only (it holds email addresses; so does the database). `manual/restore-contribute.yaml` is a Job, run by hand (the runbook, §6), that restores one: it refuses while anything has the database open, keeps the database it replaces (SQLite's online backup, WAL included), drops every session and OAuth code and token, and re-applies the closures and suspensions made since the copy from the database it replaces. Which storage the backup claim is on is **the homelab's choice**: as written it is `local-path`, likely the same disk as the database, which covers corruption and mistakes but not a lost disk, unless the homelab's backups copy its directory off the node or it gets a storage class that lives elsewhere. (Litestream to object storage can replace it if the homelab gets an S3-compatible store.)
- **Secrets** (the `Secret` `labyrinthe-contribute`, which the homelab creates, never in this repository): `SESSION_SECRET` (it signs the sign-in flow and the CSRF tokens; sessions are stored hashed), the Google OAuth client (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`), the GitHub OAuth app for the admin page (`GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`; optional), and the filing App (`GITHUB_APP_ID`, `GITHUB_APP_INSTALLATION_ID`, and its key as `github-app-private-key.pem`, mounted as a file at `/secrets/github-app/private-key.pem` rather than put in the environment). The Deployment names the keys and never holds a value. The take-up App's key isn't here: it stays in GitHub Actions ([Take-up](take_up.md)).
- `networkpolicy-contribute.yaml`: the contribute pods get **egress on 443** (Google's OAuth endpoints and `api.github.com`; a vanilla NetworkPolicy can't name hosts, so any public address: private, link-local and CGNAT ranges are left out) and **DNS** to CoreDNS. The reading pods and the backup job keep no egress at all.
- **Routing:** `ingressroute-contribute.yaml`, a Traefik `IngressRoute` on the `tunnel` entrypoint, sends `/contribute` and the OAuth metadata (`/.well-known/oauth-authorization-server`, `…/contribute`, and `/.well-known/oauth-protected-resource/contribute/mcp`) to the contribute Service, at a higher priority than reading's Ingress, which keeps everything else, on the same hostname, so the site links one address. It is here rather than a path in the homelab's generated Ingress because each rate limit needs a router of its own. Rate limits per `Cf-Connecting-IP` (`middleware-contribute-*.yaml`):
  - the browser pages (`/contribute/` and `/contribute`: the suggest page and its Check, account, sign-in, consent, admin): 1 request a second, bursts of 20;
  - the suggest page's live preview (`/contribute/suggest/preview`), on a budget of its own so that it never uses up the pages' or Send's: 5 a second, bursts of 50 (the script asks 800 ms after typing pauses, so a dozen players behind one address stay under it; the app runs at most a few checks at once, which bounds the cost). The script ignores its 429s;
  - `/contribute/mcp`, `/contribute/oauth/token`, `/contribute/oauth/revoke` and the OAuth metadata: as high as reading's (20 a second, bursts of 200), since hosted assistants call from their vendor's few egress addresses, so many contributors share one. The server's per-account limits bound what each can send.
  - `/contribute/oauth/register` (open to anyone, and stored): 10 a minute, bursts of 10. Registration comes from the vendor's addresses, so it is per vendor: raise it if connecting gets 429s.
  - what files a request from a browser, `/contribute/confirm/`, `/contribute/suggest/send` and `/contribute/suggest/report`: one budget of 10 a minute, bursts of 10.
  - Over a browser route's limit, `middleware-contribute-too-many.yaml` (Traefik's errors middleware) replaces the bare 429 with the app's `/contribute/too-many` page, which says to wait a minute and go back (what was typed is still on the page), with `Retry-After: 60`.
- `servicemonitor-contribute.yaml` and `prometheusrule-contribute.yaml` ([Monitoring](monitoring.md#contributing)). Reading's rules filter on `service="labyrinthe-chat"`, since the contribute pods export the same tool-call metrics for `/contribute/mcp`.
- In the homelab repository: the Secret, the backup claim's storage (or a backup of its directory), and nothing for the route, which is here.
