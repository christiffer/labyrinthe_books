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

The [chat server](chat_server.md) runs on the homelab Kubernetes cluster, for now. Everything homelab-specific is in this page and the manifests, so a move to another host later changes only them.

## Pull, not push
CI only pushes images to GHCR ([Index publishing](index_publishing.md)). A GitOps controller in the cluster notices a new image and rolls it out. So:
- the cluster needs no inbound access from GitHub;
- no cluster credentials are stored in GitHub;
- a homelab outage doesn't fail the books' CI.

The image is public (the rules index in it is already public on the site), so pulling needs no secret.

## Workload
Namespace `labyrinthe-chat`:
- A **Deployment** with 2 replicas, so a node drain or a rollout doesn't interrupt lookups. It is stateless, so it needs no volume. Requests: 100m CPU and 256 Mi memory, with a 512 Mi limit. Both editions are in memory, to be measured.
- The rollout is `RollingUpdate` with `maxUnavailable: 0`, gated by `/readyz`, so a bad image never replaces a working one.
- A **PodDisruptionBudget** of `minAvailable: 1`, and replicas spread across nodes.
- A **Service** (ClusterIP) and an **Ingress** for `/mcp` only, with TLS from cert-manager. The ingress's per-IP rate limit carries the fair-use limits, and its access logs are off for this host.
- A **ServiceMonitor** (or scrape annotations) for `/metrics`.
- `NetworkPolicy`: ingress from the ingress controller and Prometheus only; no egress, since the server needs nothing outside.

Manifests: `chat/deploy/` (Kustomize), in this repository beside the code, which the controller syncs. Alternatively they could go in the homelab's own GitOps repository (see Open questions).

## Exposure
Assistants call the server from their vendors' clouds, so `/mcp` must be reachable from the internet over HTTPS with a public certificate. Options, depending on the homelab:
- **A tunnel** (Cloudflare Tunnel, Tailscale Funnel): no open port and no home IP exposed. The tunnel's own DDoS protection sits in front of the ingress's rate limit. The ingress must take the client IP from the tunnel's header for per-IP limits to work. This is the recommended option.
- **A port forward** to the ingress controller, with dynamic DNS. It is the simplest, but it exposes the home IP and line.

## Open questions
- Which GitOps controller the cluster runs (Argo CD with Image Updater, Flux image automation, or none yet), and its poll interval.
- Which ingress controller (for the rate-limit annotations) and how it is exposed (tunnel or port forward).
- Whether the manifests live here, in `chat/deploy/`, or in the homelab's repository.
- Whether Prometheus (with the Operator) already runs there.
