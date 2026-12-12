---
fqn: labyrinthe::books::site::speed
title: Speed
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Speed

`labyrinthe::books::site::speed`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

Pages load quickly, on a phone as on a computer. Speed is measured by one indicator with a target, so that "quickly" means the same to everyone.

## User stories

- As a reader, I want pages to load quickly, so that looking up a rule doesn't keep me waiting.
- As a product owner, I want a target for page speed, so that I know whether the site is fast enough and when it gets slower.

## Business rules

1. Service level indicator: the share of page loads in which the page's main content is shown within 2 seconds, on a typical phone over a mobile connection.
2. Target: at least 95% of page loads, over any 28 days.
3. The indicator isn't measured yet; measuring it is future work on observing the site.
4. Images and lettering are sent no larger than the reader's screen needs.
5. Search never delays the page it is on.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
