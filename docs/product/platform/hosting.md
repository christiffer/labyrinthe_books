# Hosting

`labyrinthe::books::platform::hosting`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions · changes planned in Word round trip |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Deployments for the gateway (including the MCP server), behind the cluster's ingress with TLS.

## User stories

- As the operator, I want one deployment I can upgrade by changing an image tag, so that releases of the service are routine.

## Business rules

1. Host (to be chosen): one for the gateway and MCP.
2. A single gateway replica is enough; it must restart cleanly, rebuilding what it caches from GitHub.
3. Health and readiness endpoints for the cluster.
4. *Planned in Suggestions:* A second host serves the public previews.
5. *Planned in Word round trip:* The gateway serves the Word upload page and export downloads.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain::image`](../build/toolchain/image.md): Toolchain image
- [`labyrinthe::books::platform::secrets`](secrets.md): Secrets
- [`labyrinthe::books::platform::storage`](storage.md): Storage. Planned in Suggestions.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway`](../gateway/README.md): Gateway
- [`labyrinthe::books::mcp::server`](../mcp/server.md): MCP endpoint
- [`labyrinthe::books::ci::previews`](../ci/previews/README.md): Public previews
