# Google sign-in

`labyrinthe::books::identity::login::google`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity::login`](README.md) |

## Overview

"Sign in with Google" through a Google Cloud OAuth client in production mode.

## User stories

- As a club member with a Google account, I want to sign in in one click, so that contributing is easy.

## Business rules

1. Scopes `openid email profile` only.
2. Only verified Google emails are accepted.
3. The OAuth consent screen names the club and links the contribution terms and privacy notice.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::secrets`](../../platform/secrets.md): Secrets

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
