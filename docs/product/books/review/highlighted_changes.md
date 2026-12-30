---
fqn: labyrinthe::books::review::highlighted_changes
title: Highlighted changes
status: existing
uses:
  - labyrinthe::books::print
  - labyrinthe::books::content::shared_content
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Highlighted changes

`labyrinthe::books::review::highlighted_changes`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::review`](README.md) |

## Overview

A book printed with its changes marked: new text in blue, removed text struck through, a bar in the margin beside each change, and a list of the changed pages at the front.

## User stories

- As a reviewer who doesn't read code, I want a proposed change shown in the book itself, so that I can judge it as it will read.
- As a player, I want to see what changed since the last signed-off edition, so that I don't have to reread the whole book.

## Business rules

1. Changes to the rules' words are marked; changes to the look aren't.
2. Removed entries are shown, marked as removed.
3. A change to shared text is marked in every book that prints it.
4. Text that only moved isn't marked, except where its words changed.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::preview`](preview.md): Preview
- [`labyrinthe::books::review::documents`](documents/README.md): Review documents (planned: Draft rules and review documents)
- [`labyrinthe::books::review::documents::one_page`](documents/one_page.md): One-page summary (planned: Draft rules and review documents)
- [`labyrinthe::books::review::documents::collated`](documents/collated.md): Collated draft (planned: Draft rules and review documents)
- [`labyrinthe::books::releases`](../releases/README.md): Releases
