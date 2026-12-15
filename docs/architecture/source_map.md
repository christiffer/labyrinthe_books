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

For every target in the [rules index](rules_index.md), the source its words come from, so that a suggestion about an entry on the site or in chat can be applied to the file the committee edits. It is built in CI with the index, from the sources alone, and needs no change to the books' Typst. So it renders nothing differently.

## What it maps
`index/sources.json`, keyed by target (`<book>:<slug>`):

| Source | Editable parts | Example |
| --- | --- | --- |
| A data file | its prose fields, by path: those the file's schema marks as Markdown (`description`, `background`, `notes`, `levels[2].description`, `stats.Range`, …) | `books/wizards-grimoire/data/spells/teleport.yaml` |
| A Markdown text file, or one of its sections | the file's text, or the text under one of its headings up to the next heading at the same level | `books/evolution-races/text/baronial_other_races.md#blauz` |
| Layout | nothing: words in a chapter's `.typ` (its headings, prose written into it, tables set in code) | `books/en-garde/chapters/combat.typ` |

Each record also gives the **owner** (the book whose folder holds the file), the **books that print it** (every book that includes the file by path, from shared content, #161) and whether its heading is **renameable**: a heading inside a Markdown file is (product `what_can_be_changed` 3), an entry's title or a chapter's heading isn't.

## How it is built
A step of `scripts/rules-index.sh`, after the index entries:
1. **Data files:** each file under `books/<book>/data/` is a target of the book through its `id`, or its title's slug, and of every book whose sources name its path (an include line, a post-8th row given as a path, a chapter's `yaml("/books/…")`).
2. **Markdown text:** each chapter's `.typ` is read in order: a heading line (`== Title`, `== Title <label>`) starts a target, and a `prose(read("…"))` under it names the text file its body comes from. Headings inside the Markdown file are targets of their own. `<!-- include: … -->` lines are followed to their files.
3. **Anything else** is layout.

**Checked against what is printed.** Under `STRICT` (so in `devbox run check`), each mapped part's text, rendered with the same Markdown rules, must appear in the target's printed text in the index. A target whose mapping doesn't match fails the check, so a new chapter pattern can't quietly map words to the wrong file. Targets that are layout are listed, not failed.

## The sources ship with the index
The [chat server](chat_server.md) applies suggestions to the edition the contributor read. So the release's sources (`books/**/*.yaml`, `books/**/*.md`, `books/lib/schemas/`, `GLOSSARY.md`) go into the index folder as `sources/`, and into the image with it. They are a few MB, and public already.

## Decisions to take
- **Partial entries.** A class's levels table is several fields in one file. The editor offers each prose field of the entry on its own, labelled ("Level 3"), rather than the whole file.
