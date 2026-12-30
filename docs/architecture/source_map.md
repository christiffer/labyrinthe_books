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

Each target has a list of **parts**, in the order printed, and three more fields: **`layout`**, **`renameable`** and **`books`**.

| Part | What a suggestion may change | Example |
| --- | --- | --- |
| `{file, field}`: a data file's field | its prose and its values: every string or number, by path, except names, paths, fixed labels and row keys (below) | `books/wizards-grimoire/data/spells/teleport.yaml` `stats.Range` |
| `{file, section}`: a Markdown text file's section | the text before its first heading (`section: null`), or a heading and its text up to the next heading, whatever its level | `books/evolution-races/text/baronial_other_races.md` `blauz` |

- **What is a value.** One rule, `wording()` in `scripts/source_map.py`: prose and values (costs, life, ranges, table cells, as strings or numbers) are parts. Not under these keys: names (`title`, `name`, `id`, `index`: an entry's title isn't renamed by a suggestion), paths (`faith`, `image`), fixed labels (a table's `columns`, a guild section's `label`), row keys (`level`, `rank`, `stage`, `tier`, a cost row's `class`, a race's `class_options`), a post-8th ability's table (`stats.T`, which its heading gives and which isn't printed), and layout (`widths`). True/false flags (`retained`) aren't either. A stat's name (`Range`) is a key, so it's never a part.
- **Repeated headings.** A file that repeats a heading (`clans/4.md` has eleven "History") gives each repeat **`n`**: 2 for the second, 3 for the third… The first has none.
- **Included text.** A field or section that is nothing but `<!-- include: … -->` (or `<!-- power: … -->`) lines isn't a part: the included file's part carries its words, in every book that prints it. A part that mixes its own words with such lines lists them in **`keep`**: a suggestion changes the words around them and keeps them as they are.
- **`layout`** is true when a target prints text but has no parts: its words are a chapter's `.typ` (headings, prose written into it, tables set in code), so a suggestion about it can only be a report.
- **`renameable`** is true for a heading target printed from a Markdown heading (in a text file, or inside a data file's prose field): product `what_can_be_changed` 3. An entry's title, a guild, a chapter's heading aren't.
- **`books`** are the books that print one of the target's parts: shared content (#161) and the church essentials a Guild Directory guild prints from Divine Guidance.

## How it is built
`scripts/source_map.py`, a step of `scripts/rules-index.sh` after the index entries (#559). It doesn't parse chapters: it places each part **where the book prints its words**, compared with each target's printed text in the index (letters and digits, lower case, digits apart from letters, links' addresses and markup dropped).
1. **What each book prints.** Its own data and text files (not the generated `_*.yaml` lists), the files its chapters name, and, in turn, what those name: a whole file, an include line's field (`#description`), one field a chapter reads (`yaml("…").background`), or a guild's `faith`, of which it prints the church's essentials (the text under its title and the sections `faith-essentials` prints). Of a class with an "at 8th level" section, Evolution (Classes) prints the by-level tables, and the class's own book the rest; of a life scale, its own book prints the 8th-level life, and Evolution (Classes) all of it (#600).
2. **A data file is placed as a unit.** Each entry (the file, or each titled item of a file that is a list, such as a post-8th table) gets one **anchor**: the target of its `id`, index term or title that prints all its parts (or half of them and its longest); else the one deepest target that prints the whole entry in order (a table with no heading of its own); else, only for an entry with a part of eight words or more, the deepest target that prints that part. Nothing else: no search across the book.
3. **Its fields stay at the anchor**, unless a target under it is printed from that very field: a titled sub-entry the file defines (a class's version, a section's power), a heading the entry's component prints the field under ("Post 8th Level Development", for parts of three words or more), or a Markdown heading inside the field, which gets the field's part too. A short part is never placed by its words alone.
4. **A Markdown section** goes to the target of its heading's slug (or one of its aliases) at or after the file's previous section; the text before its first heading, if it has three words or more, to the one deepest target that prints it. A guild's church essentials go to the guild.
5. **Every placement is checked**: the target, with the targets under it, must print the part's words. Anything a target prints that no part accounts for is layout.

What this guarantees is narrower than "never wrong": a part is only placed on its own entry's target, or under it, and only where its words are printed. It can still be placed wrongly where the index's own text is (an entry's text that runs on into the next, #504). Parts a book prints but that aren't placed in it are listed in the build's output by book, not failed: a suggestion about them can only be a report. On this run, 6,496 targets had sources, 51 were layout (1%), and 13 parts weren't placed.

## The sources ship with the index
The [chat server](chat_server.md) applies suggestions to the edition the contributor read. So the release's sources (`books/*/data/**/*.yaml` but not the generated `_*.yaml` lists, `books/*/text/**/*.md`, `books/lib/schemas/`, `GLOSSARY.md`) go into the index folder as `sources/`, and into the image with it. They are about 5 MB in some 3,000 small files (16 MB on disk), and public already.

## Decisions to take
- **Partial entries.** A class's levels table is several fields in one file. The editor offers each part of the entry on its own, labelled ("Level 3"), rather than the whole file.
