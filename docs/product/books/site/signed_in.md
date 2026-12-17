---
fqn: labyrinthe::books::site::signed_in
title: Signed in across the site
status: planned
milestone: one_site
uses:
  - labyrinthe::books::suggestions::accounts::sign_in
  - labyrinthe::books::suggestions::on_the_site
depends_on:
  - labyrinthe::books::suggestions::accounts::sign_in
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Signed in across the site

`labyrinthe::books::site::signed_in`

| | |
| --- | --- |
| Status | Planned · One site |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

A reader signs in once, anywhere on the site, and stays signed in on every page: the site says who they are, and suggesting an edit starts from the passage they are reading, with no second sign-in. Reading never needs an account.

## User stories

- As a contributor, I want to sign in once for the whole site, so that suggesting an edit doesn't interrupt my reading with a sign-in.
- As a contributor, I want to see that I'm signed in, and as whom, so that I know which name a suggestion will be credited to.
- As a player, I want to read every page without signing in, so that looking up a rule costs me nothing.

## Business rules

1. Every page can be read without an account, signed in or not.
2. A signed-in reader sees, on every page, the name they are credited by and a way to sign out.
3. Signing in or out from any page brings the reader back to the same page and passage.
4. "Suggest an edit" on a page for a signed-in reader opens the editor without asking them to sign in again.
5. The site's pages are the same for every reader; only the sign-in line and the editor depend on who is signed in, so a page is never held up by sign-in.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts::sign_in`](../suggestions/accounts/sign_in.md): Signing in (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](../suggestions/on_the_site.md): Suggesting on the site (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::suggestions::accounts::sign_in`](../suggestions/accounts/sign_in.md): Signing in (planned: Suggestions)

## Used by

Features that use or depend on this one.

None.
