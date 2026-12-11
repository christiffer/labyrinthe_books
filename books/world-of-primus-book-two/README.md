# The World of Primus: Book Two

The Realm of Glass, part 2: the regions, cities and other places of the Labyrinthian Empire. Transcribed from `World of Primus/World of Primus Vol 2 - Realm of Glass Part 2.pdf`. The book's layout is described in [`books/README.md`](../README.md).

Each chapter in `chapters/` reads its Markdown from `text/`, except From the Almanacs, which renders every file in `data/almanac/` (one place, people or event per file, `feature.schema.json`, from the Almanacs: #182):

- `text/cities/`: one file per city, which `chapters/cities.typ` reads after `text/cities.md` (the chapter's opening).
- `text/non-human-settlements/`: the Non-Human Settlements chapter in three parts, one per conversion chunk.

Headings: a place is `##`, a section of it (Life in the City, Law and Order, …) `###`, and a tavern, village or event `####`.
