# Hosting

`labyrinthe::books::platform::hosting`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Deployments for the gateway (including the MCP server) and the preview server, behind the cluster's ingress with TLS.

## User stories

- As the operator, I want one deployment I can upgrade by changing an image tag, so that releases of the service are routine.

## Business rules

1. Hosts (to be chosen): one for the gateway and MCP, one for previews.
2. A single gateway replica is enough; it must restart cleanly (state lives in storage, not the pod).
3. Health and readiness endpoints for the cluster.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::toolchain_image`](toolchain_image.md): Toolchain image
- [`labyrinthe::books::platform::storage`](storage.md): Storage
- [`labyrinthe::books::platform::secrets`](secrets.md): Secrets

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::previews`](../ci/previews/README.md): Public previews
- [`labyrinthe::books::platform::site_hosting`](site_hosting.md): Site hosting
- [`labyrinthe::books::gateway`](../gateway/README.md): Gateway
- [`labyrinthe::books::mcp::server`](../mcp/server.md): MCP endpoints
