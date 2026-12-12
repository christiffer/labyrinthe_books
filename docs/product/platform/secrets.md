# Secrets

`labyrinthe::books::platform::secrets`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Credentials the services hold: the repository webhook's secret.

*Planned in Suggestions:* Suggestions add the GitHub App's private key, the Google OAuth client secret, the session signing key and the preview upload token (also a GitHub Actions secret).

## User stories

- As the operator, I want secrets out of the repository and rotatable, so that a leak is contained.

## Business rules

1. Kubernetes Secrets (or the cluster's secret manager); never in the repository, images or logs.
2. Each secret can be rotated without data loss.
3. *Planned in Suggestions:* Rotating the session signing key signs everyone out.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::platform::hosting`](hosting.md): Hosting
- [`labyrinthe::books::gateway::content_sync`](../gateway/content_sync.md): Content sync
- [`labyrinthe::books::ci::previews::upload`](../ci/previews/upload.md): Preview upload
- [`labyrinthe::books::identity::login::google`](../identity/login/google.md): Google sign-in
- [`labyrinthe::books::gateway::github_app`](../gateway/github_app.md): GitHub App
