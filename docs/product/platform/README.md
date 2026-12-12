# Platform

`labyrinthe::books::platform`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::platform::hosting`](hosting.md)<br>[`labyrinthe::books::platform::toolchain_image`](toolchain_image.md)<br>[`labyrinthe::books::platform::site_hosting`](site_hosting.md)<br>[`labyrinthe::books::platform::storage`](storage.md)<br>[`labyrinthe::books::platform::secrets`](secrets.md)<br>[`labyrinthe::books::platform::backups`](backups.md)<br>[`labyrinthe::books::platform::monitoring`](monitoring.md) |

## Overview

Where the new services run: the homelab Kubernetes cluster, reached through its existing ingress.

## User stories

- As the operator, I want the services deployed and run the same way as my other workloads, so that running them takes little effort.

## Business rules

1. The released site stays on GitHub Pages until a feature needs it on the cluster (see Site hosting). Released PDFs stay attached to GitHub releases either way, so the rules remain readable if the homelab is down.
2. Everything is declared (manifests or a Helm chart in the repository), so it can be rebuilt elsewhere.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
