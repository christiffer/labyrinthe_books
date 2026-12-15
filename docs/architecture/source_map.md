---
component: source_map
title: Source map
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions::what_can_be_changed
  - labyrinthe::books::suggestions::before_sending
  - labyrinthe::books::suggestions::filing
---

# Source map

For every target in the [rules index](rules_index.md), the source its words come from, so that a suggestion about an entry on the site or in chat can be applied to the file the committee edits. It is built in CI with the index, from the sources and the index alone, and needs no change to the books' Typst. So it renders nothing differently.

## What it maps
`index/sources.json`, keyed by target (`<book>:<slug>`):

| Source | Editable parts | Example |
| --- | --- | --- |
| A data file | its prose fields, by path: those the file's schema marks as Markdown (`description`, `background`, `notes`, `levels[2].description`, `stats.Range`, …) | `books/wizards-grimoire/data/spells/teleport.yaml` |
| A Markdown text file, or one of its sections | the file's text, or the text under one of its headings up to the next heading at the same level | `books/evolution-races/text/baronial_other_races.md#blauz` |
| Layout | nothing: words in a chapter's `.typ` (its headings, prose written into it, tables set in code) | `books/en-garde/chapters/combat.typ` |

Each record also gives the **owner** (the book whose folder holds the file), the **books that print it** (every book that includes the file by path, from shared content, #161) and whether its heading is **renameable**: a heading inside a Markdown file is (product `what_can_be_changed` 3), an entry's title or a chapter's heading isn't.

## How it is built
`scripts/source_map.py`, a step of `scripts/rules-index.sh` after the index entries (#559; details in [Rules index](rules_index.md#the-source-map)). It doesn't parse chapters: it places each part of each source **where the book prints its words**.
1. **A part** is a data file's string field, or a Markdown file's section (the text before its first heading, or a heading and its text). Its words are compared with each target's printed text in the index (letters and digits, lower case, links' addresses and markup dropped).
2. **A part goes to the deepest target that prints it**, with the targets under it. Repeats (the same words in a class's three versions, `history~5`) are told apart by the file's order and the entry around each part (a table's row, a version).
3. **Anything a target prints that no part accounts for** is layout.

**Checked by construction.** A part is only mapped where its words are printed, so a mapping can't point at the wrong text. Parts no book prints whole (a data file no chapter uses, or text the build prints differently) are listed in the build's output, not failed: a suggestion about them can only be a report. On the first run, 5,918 targets had sources, 620 were layout (9%), and 20 parts weren't placed.

## The sources ship with the index
The [chat server](chat_server.md) applies suggestions to the edition the contributor read. So the release's sources (`books/**/*.yaml`, `books/**/*.md`, `books/lib/schemas/`, `GLOSSARY.md`) go into the index folder as `sources/`, and into the image with it. They are a few MB, and public already.

## Decisions to take
- **Partial entries.** A class's levels table is several fields in one file. The editor offers each prose field of the entry on its own, labelled ("Level 3"), rather than the whole file.
