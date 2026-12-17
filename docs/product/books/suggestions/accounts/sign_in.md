---
fqn: labyrinthe::books::suggestions::accounts::sign_in
title: Signing in
status: planned
milestone: suggestions
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Signing in

`labyrinthe::books::suggestions::accounts::sign_in`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions::accounts`](README.md) |

## Overview

Contributors sign in with their Google account. Other ways to sign in can be added later.

## User stories

- As a contributor, I want to sign in with my Google account, so that I'm suggesting within a minute.

## Business rules

1. The first sign-in creates the account.
2. No password is kept for a contributor.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::signed_in`](../../site/signed_in.md): Signed in across the site (planned: One site)
- [`labyrinthe::books::chat::connecting`](../../chat/connecting.md): Connecting an assistant (planned: Rules in chat)
