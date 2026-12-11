# Guild Directory

The guilds, churches and factions of the Empire, their benefits and statuses, and Demon Touched and Fey Touched patronage. With the forums, it supersedes the Labyrinthe Almanac and the Companion for these. Transcribed from `Guild Directory/Labyrinthe_Guild_Directory_17.0_Dec2026.pdf` (Edition 17.0, December 2026). The book's layout is described in [`books/README.md`](../README.md).

- `text/intro.md`, `maintaining.md`, `demon_touched.md`, `fey_touched.md`: the general rules and patronage chapters.
- `data/political/`, `data/professional/`, `data/churches/`, `data/social/`: one guild per file (`guild.schema.json`, rendered by `guild-entry`), each on a new page, in the order of the folder's `_order.yaml`. A church names its Divine Guidance file in `faith`: Divine Guidance owns its officers, prerequisites, ethos, restrictions and miracle lists, and the Guild Directory only its guild benefits, statuses and guild notes.
- `data/factions/`: the entries with no current guild board, one per file, sharing pages; `text/factions.md` is the section's introduction.

Text the source prints in blue (retained from older sources) is marked `retained: true`. The source's contents aren't transcribed: the index is generated.
