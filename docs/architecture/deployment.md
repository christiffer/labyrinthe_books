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
CI only pushes images to GHCR ([Index publishing](index_publishing.md)) and changes files in this repository. The homelab's Argo CD syncs `chat/deploy/` from GitHub (anonymously, since the repository is public) and rolls the change out. So:
- the cluster needs no inbound access from GitHub;
- GitHub holds no cluster credentials;
- a homelab outage doesn't fail the books' CI.

The image is public (the rules index in it is already public on the site), so pulling needs no secret.

## Rolling out a new image
The homelab has no Argo CD Image Updater (versions there are bumped by Renovate). Proposed: **CI pins the new tag in git.** After pushing an image, the workflow sets `newTag: sha-<commit>` in `chat/deploy/kustomization.yaml` and commits it to `main` as `github-actions[bot]`, with `[skip ci]` and only that line changed. Argo CD picks it up on its next poll, about 3 minutes later.
- The deployed version is in git, so a rollback is a revert.
- No new component in the homelab, and no GitHub write credential held there.
- Alternative: install Image Updater with `argocd` write-back. That means a new homelab app, egress to ghcr.io, and an `ignoreDifferences` on the root app for `/spec/source/kustomize/images`, which self-heal otherwise reverts. Its `git` write-back would need a GitHub credential in the homelab.

## Split between the two repositories

**In this repository, `chat/deploy/`** (Kustomize; modelled on the homelab's `apps/headlamp/`):
- `namespace.yaml`: `labyrinthe-chat`, with Pod Security `restricted` (`warn`/`audit`, as the homelab does, and `enforce`, since the server needs nothing more).
- `deployment.yaml`: 2 replicas, label `app: labyrinthe-chat`, non-root, read-only root filesystem, no service-account token. Requests 100m CPU / 256 Mi, limit 512 Mi (to be measured). It uses `RollingUpdate` with `maxUnavailable: 0` and the `/readyz` readiness probe, so a bad image never replaces a working one. Replicas are spread across nodes.
- `pdb.yaml`: `minAvailable: 1`. It is new to the homelab (no app has one), but it is what keeps lookups up through node drains, which the availability target relies on.
- `service.yaml`: ClusterIP, with the app port and a `metrics` port.
- `middleware.yaml`: a Traefik `Middleware` with `rateLimit` (`average: 1`, `period: 1s`, `burst: 20`, so about 60 a minute). It is keyed on **`sourceCriterion.requestHeaderName: Cf-Connecting-IP`**: every request reaches Traefik from a cloudflared pod, so the default key would put all players in one bucket.
- `servicemonitor.yaml`: the `metrics` port, with label `release: kube-prometheus-stack`. `prometheusrule.yaml` holds the availability recording rules and burn-rate alerts, with the same label (see [Monitoring](monitoring.md)).
- `networkpolicy.yaml`: default-deny, plus ingress from Traefik (`kube-system`, `app.kubernetes.io/name: traefik`) on the app port and from the `monitoring` namespace on the metrics port. It allows no egress at all, not even DNS, since the server looks nothing up. Ports are the container ports, since policies match after DNAT.
- `kustomization.yaml`: the above, and `images:` with the pinned tag.

**In the homelab repository** (one PR there):
- `kubernetes/argocd-apps/labyrinthe-chat.yaml`: a plain Argo CD `Application` (the ApplicationSet only takes the homelab's own repository) with `repoURL: https://github.com/christiffer/labyrinthe_books.git`, `targetRevision: main`, `path: chat/deploy`. It has automated prune and self-heal, plus `CreateNamespace` and `ServerSideApply`, as the other apps do.
- A `network.yaml` entry for the hostname with `access.public: true`. That gives the proxied Cloudflare DNS record (`tofu apply`) and the generated Ingress, with class `traefik` and the hostname, kept in the homelab like every other hostname. Its only addition is the annotation `traefik.ingress.kubernetes.io/router.middlewares: labyrinthe-chat-rate-limit@kubernetescrd`, for the `/mcp` path.
- A rule in `apps/cloudflared/configmap.yaml` sending the hostname to Traefik, and a bump of `homelab/config-revision` (cloudflared doesn't reload its config).

## Exposure and TLS
Through the existing **Cloudflare Tunnel**: player's assistant → Cloudflare (TLS, DDoS protection) → cloudflared → Traefik (`web`, HTTP) → the server. TLS ends at Cloudflare's edge, as for the homelab's other public services, so the server needs no certificate. The hostname is one level under `christiffer.com` (e.g. `labyrinthe-chat.christiffer.com`), which Cloudflare's Universal SSL covers. It is proxied, so the home IP isn't exposed.

Cloudflare's own rate limiting or WAF rules could later move the fair-use limits to the edge. The Traefik middleware is enough to start.

## Notes
- Alertmanager in the homelab has no receivers yet, so the burn-rate alerts are recorded but page nobody. The external probe's issues (see [Monitoring](monitoring.md)) are what actually notifies.
- Argo CD already has egress to github.com on 443.
