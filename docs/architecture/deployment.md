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
- GitHub holds no cluster credentials, and the homelab holds only a read-only one for the image (below);
- a homelab outage doesn't fail the books' CI.

The image's package is **private by design**: the homelab pulls it with its owner's credentials (a GitHub token with `read:packages` only), kept in the homelab as a pull secret for the `labyrinthe-chat` namespace and as Image Updater's registry credential for ghcr.io.

## Rolling out a new image
**Argo CD Image Updater**, installed in the homelab for this (and available to its other apps). CI pushes `sha-<code commit>-<edition>` and moves `latest` ([Index publishing](index_publishing.md)). Image Updater follows `latest` with the **`digest`** strategy: when the digest behind `latest` changes, it sets the Application's image to `ghcr.io/christiffer/labyrinthe-chat:latest@sha256:…`, and Argo CD rolls it out.
- **Write-back `argocd`**: it changes the Application in the cluster, not git. It needs no credential for this repository, and CI makes no commits.
- The root app's self-heal would revert that change, so the `labyrinthe-chat` Application is listed in the root app's `ignoreDifferences` for `/spec/source/kustomize/images`.
- The image registry is polled every 2 minutes (Image Updater's default), so a release is served a few minutes after its image is pushed.
- The version being served is visible in Argo CD and on `/readyz`, and the probe checks it ([Monitoring](monitoring.md)). Rolling back means pointing `latest` at the previous image (re-tagging the previous `sha-<code commit>-<edition>`), or pausing the updater and setting the image by hand.

## Split between the two repositories

**In this repository, `chat/deploy/`** (Kustomize; modelled on the homelab's `apps/headlamp/`):
- `namespace.yaml`: `labyrinthe-chat`, with Pod Security `restricted` (`warn`/`audit`, as the homelab does, and `enforce`, since the server needs nothing more).
- `deployment.yaml`: 2 replicas, label `app: labyrinthe-chat`, non-root, read-only root filesystem, no service-account token, and `imagePullSecrets` naming the pull secret the homelab provides. Requests 100m CPU / 256 Mi, limit 512 Mi (to be measured). It uses `RollingUpdate` with `maxUnavailable: 0` and the `/readyz` readiness probe, so a bad image never replaces a working one. Replicas are spread across nodes.
- `pdb.yaml`: `minAvailable: 1`. It is new to the homelab (no app has one), but it is what keeps lookups up through node drains, which the availability target relies on.
- `service.yaml`: ClusterIP, with the app port and a `metrics` port.
- `middleware.yaml`: a Traefik `Middleware` with `rateLimit` (`average: 20`, `period: 1s`, `burst: 200`). It is high because players' assistants reach the server from their vendor's few egress addresses, so many players share one client address; it only stops one source from taking the whole server, and the server's cap on requests in flight (`MAX_CONCURRENT_REQUESTS`, 503 beyond it) protects the host. It is keyed on **`sourceCriterion.requestHeaderName: Cf-Connecting-IP`**: every request reaches Traefik from a cloudflared pod, so the default key would put all players in one bucket. The header can be trusted only because the route can be reached only through cloudflared (below).
- `servicemonitor.yaml`: the `metrics` port, with label `release: kube-prometheus-stack`. `prometheusrule.yaml` holds the availability recording rules and burn-rate alerts, with the same label (see [Monitoring](monitoring.md)).
- `networkpolicy.yaml`: default-deny, plus ingress from Traefik (`kube-system`, `app.kubernetes.io/name: traefik`) on the app port and from the `monitoring` namespace on the metrics port. It allows no egress at all, not even DNS, since the server looks nothing up. Ports are the container ports, since policies match after DNAT.
- `kustomization.yaml`: the above, and `images:` naming `ghcr.io/christiffer/labyrinthe-chat:latest` (Image Updater adds the digest).

**In the homelab repository** (one PR there, branch `feat/labyrinthe-chat`):
- **Argo CD Image Updater** v1.x, installed with Argo CD from its upstream `install.yaml` (`kubernetes/apps/argocd/`), in the `argocd` namespace, whose existing egress on 443 reaches GHCR. `argocd-apps/image-updater-labyrinthe-chat.yaml` is its `ImageUpdater` for this app: image `ghcr.io/christiffer/labyrinthe-chat:latest`, strategy `digest`, write-back `argocd`, and the pull secret below, since the package is private.
- `argocd-apps/labyrinthe-chat-server.yaml`: a plain Argo CD `Application` (the ApplicationSet only takes the homelab's own repository) with `repoURL: https://github.com/christiffer/labyrinthe_books.git`, `targetRevision: main`, `path: chat/deploy`, automated prune and self-heal, and `ServerSideApply`.
- `ignoreDifferences` on the root app for that Application's `.spec.source.kustomize`, with `RespectIgnoreDifferences`, so self-heal and syncs keep Image Updater's digest.
- **Pull secrets** `ghcr-pull`, External Secrets from one SSM parameter (the owner's GitHub token with `read:packages` only): one in `labyrinthe-chat` for the kubelet, and one in `argocd` for Image Updater, which reads secrets only in its own namespace.
- A `network.yaml` entry, `labyrinthe-chat` (hostname `rules`, `public: false` until the formal agreement). Its `managed_by: external` (new) makes the generator write only the Ingress (`kubernetes/apps/labyrinthe-chat/`, an ApplicationSet entry), since the Service is here. The Ingress names the rate-limit middleware and the entrypoint `tunnel` only.
- **The `tunnel` entrypoint:** a Traefik port (8090) that isn't on the LoadBalancer, reached through a ClusterIP Service `traefik-tunnel`. cloudflared sends `rules.christiffer.com` there, so no one on the LAN can reach the route with a made-up `Cf-Connecting-IP`.
- Going public is then `public: true` in `network.yaml` and a `tofu apply` for the proxied DNS record.

## Exposure and TLS
Through the existing **Cloudflare Tunnel**: player's assistant → Cloudflare (TLS, DDoS protection) → cloudflared → Traefik (an HTTP entrypoint only cloudflared can reach) → the server. TLS ends at Cloudflare's edge, as for the homelab's other public services, so the server needs no certificate. The hostname is **`rules.christiffer.com`**, one level under `christiffer.com`, which Cloudflare's Universal SSL covers. It moves to a domain of the Club's later: a second hostname on the same tunnel, with the old one kept as an alias so connected assistants keep working. It is proxied, so the home IP isn't exposed.

Cloudflare's own rate limiting or WAF rules could later move the fair-use limits to the edge. The Traefik middleware is enough to start.

## Notes
- Alertmanager in the homelab has no receivers yet, so the burn-rate alerts are recorded but page nobody. The external probe's issues (see [Monitoring](monitoring.md)) are what actually notifies.
- Argo CD already has egress to github.com on 443.
