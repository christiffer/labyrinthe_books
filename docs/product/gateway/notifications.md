# Notifications

`labyrinthe::books::gateway::notifications`

| | |
| --- | --- |
| Status | Planned · Later |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

Email to a contributor when their proposal's status changes or the committee comments, and to the committee when someone awaits approval.

## User stories

- As a contributor, I want an email when the committee asks me something, so that I don't have to keep checking.

## Business rules

1. Opt-out per contributor; a digest rather than one email per event.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::status`](proposals/status.md): Proposal status
- [`labyrinthe::books::gateway::proposals::feedback`](proposals/feedback.md): Review feedback

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
