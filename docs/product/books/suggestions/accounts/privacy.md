---
fqn: labyrinthe::books::suggestions::accounts::privacy
title: Privacy
status: planned
milestone: suggestions
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Privacy

`labyrinthe::books::suggestions::accounts::privacy`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions::accounts`](README.md) |

## Overview

An account holds only what suggesting needs: who the contributor is (their email address), the name they are credited by, which terms they agreed and when, whether it is suspended and why, and what it has sent lately, for the daily limit.

## User stories

- As a contributor, I want my email address seen only by the rules committee, so that it isn't published.
- As a contributor, I want to close my account, so that my details are deleted.

## Business rules

1. A contributor's email address is shown only to the rules committee.
2. Closing an account deletes its details; suggestions and reports already sent stay on the public list, credited by the name they were sent under.
3. When a suspended account, or one that has reached its limit, is closed, an anonymous marker is kept, without the email address or name, so that the suspension and the day's count apply again if the same person signs in again. It goes when the suspension is lifted and the day has passed.
4. An account keeps the requests it sent (for its limits and for the committee), and the assistants it has connected, which the contributor can disconnect.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
