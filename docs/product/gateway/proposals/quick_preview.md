# Quick preview

`labyrinthe::books::gateway::proposals::quick_preview`

| | |
| --- | --- |
| Status | Planned · Later |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

The gateway renders the changed pages itself (one book, changes PDF) within seconds, before or just after submitting, instead of waiting for CI.

## User stories

- As a contributor, I want to see the changed page right away, so that I can fix a layout problem before anyone reviews.

## Business rules

1. Uses the same changes build as CI; CI's preview remains the reference.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::changes_pdf`](../../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::platform::toolchain_image`](../../platform/toolchain_image.md): Toolchain image

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
