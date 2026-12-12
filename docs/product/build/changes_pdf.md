# Changes PDF

`labyrinthe::books::build::changes_pdf`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

`devbox run changes`: a book's PDF with additions in blue, deletions struck through and a bar beside each change (#24).

## User stories

- As a reviewer who doesn't read diffs, I want a proposed change shown in the book itself, so that I can judge it as it will read.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](pdf.md): PDF build

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::compare`](../ci/compare.md): Compare
- [`labyrinthe::books::ci::previews::upload`](../ci/previews/upload.md): Preview upload
- [`labyrinthe::books::gateway::proposals::quick_preview`](../gateway/proposals/quick_preview.md): Quick preview
