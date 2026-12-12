# Download

`labyrinthe::books::word::export::download`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::export`](README.md) |

## Overview

"Edit in Word" links on each book and chapter page of the site and through the MCP tool, served from the gateway.

## User stories

- As a contributor, I want to download the chapter I'm reading, so that I can start editing straight away.

## Business rules

1. Anyone can download (the text is public); importing needs a contributor.
2. Generated on demand and cached per commit.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::word::export::render`](render.md): Render
- [`labyrinthe::books::word::export::anchors`](anchors.md): Anchors
- [`labyrinthe::books::word::export::metadata`](metadata.md): Export metadata

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::pages`](../../site/pages/README.md): Site pages
- [`labyrinthe::books::mcp::read::get_word_export`](../../mcp/read/get_word_export.md): get_word_export
