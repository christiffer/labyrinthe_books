# Changes PDF

`labyrinthe::books::build::changes_pdf`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

`devbox run changes [ref] [book…]`: a book's PDF with added text in blue, removed text struck through in blue, a blue bar beside each change and a list of the changed pages after the cover (#24). The base defaults to the latest release tag.

## User stories

- As a reviewer who doesn't read diffs, I want a proposed change shown in the book itself, so that I can judge it as it will read.

## Business rules

1. Changes to data YAML, Markdown text and chapter prose are marked; changes to Typst code aren't.
2. A removed data file is put back, marked as deleted.
3. An ordinary build is untouched by the change marking.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](pdf.md): PDF build
- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::compare`](../ci/compare.md): Compare
- [`labyrinthe::books::ci::release`](../ci/release.md): Release
