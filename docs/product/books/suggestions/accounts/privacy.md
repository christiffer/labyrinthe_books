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
- As a contributor, I want to know how long my details stay in the service's backups once I close my account, so that I know when they are gone for good.

## Business rules

1. A contributor's email address is shown only to the rules committee.
2. Closing an account deletes its details from the service at once; suggestions and reports already sent stay on the public list, credited by the name they were sent under. Copies kept for recovery keep them a while longer (rule 5).
3. When a suspended account, or one that has reached its limit, is closed, an anonymous marker is kept, without the email address or name, so that the suspension and the 24 hours' count apply again if the same person signs in again. It leaves the service when the suspension is lifted and 24 hours have passed since its last request; copies kept for recovery keep it a while longer (rule 5).
4. An account keeps the requests it sent (for its limits and for the committee), and the assistants it has connected, which the contributor can disconnect.
5. The service keeps backup copies for recovery for up to 3 weeks, wherever they are kept. A closed account's details, and an anonymous marker that has gone, can remain in those copies for up to 3 weeks, and are then gone. If the service is restored from a copy, the accounts closed since that copy was taken are closed again, and the suspensions made or lifted since are made or lifted again, before contributing reopens.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
