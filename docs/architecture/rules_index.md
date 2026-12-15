---
component: rules_index
title: Rules index
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat::reading
  - labyrinthe::books::chat::browsing
  - labyrinthe::books::chat::finding
  - labyrinthe::books::chat::citations
  - labyrinthe::books::content::cross_references::in_chat
  - labyrinthe::books::content::glossary
---

# Rules index

A set of JSON files, built in CI from a release of the books, that holds everything the chat server answers with. The server reads the files and never runs Typst.

## What it holds

`index/` (built from the release; see [Index publishing](index_publishing.md)):

| File | Contents |
| --- | --- |
| `manifest.json` | edition (`v26.12.1`), commit, build time, schema version |
| `books.json` | the catalogue in `_order.yaml` order: folder, title, site URL, PDF URL, chapters with their sections (level 2–3 headings: title, slug, URL) |
| `entries.jsonl` | one line per target (`<book>:<slug>`): title, book, chapter, kind, text, site URL, PDF page, `refs_out`, `also_in`, `text_hash` |
| `refs_in.json` | for each target, the targets that refer to it, across every book |
| `glossary.md` | `GLOSSARY.md` as is |
| `sources.json` | the source map (Suggestions, #559): for each target, the parts of the data and text files its words come from (`{file, field}` for a data file's string field, `{file, section}` for a Markdown file's section, `null` for the text before its first heading), in the order printed; `layout` when its text comes from a chapter's `.typ` only; `renameable` for a heading inside a Markdown file; the `books` that print those files. Schema: `scripts/schemas/rules-index-sources.schema.json` |
| `sources/` | the edition's sources as they are: `books/*/data/**/*.yaml` (not the generated `_*.yaml`), `books/*/text/**/*.md`, `books/lib/schemas/`, `GLOSSARY.md` (about 18 MB) |

### The source map
`scripts/source_map.py` (standard library only; `yq` turns the data files into JSON Lines for it) places each part where the book prints it: a part belongs to the deepest target whose printed text, with the targets under it, contains the part's words (letters and digits, lower case, links' addresses and markup dropped). A part split by a target of its own (a Markdown heading, a `<!-- power: … -->` line) must have every piece printed. Ties are broken by the file's order: a data file is first placed as a whole, by its `id` or title (of several targets with that slug, the one that prints most of its parts), else by the target that prints all its parts (a table), else by its longest part; each part then goes to the first target at or after the last one placed, under the entry around it in the file (a table's row, a class's version). A Markdown section goes to the target of its heading's slug at or after the file's previous section.

So a part is only ever mapped where the book prints its words, which is the check. Parts no book prints whole (a data file no chapter uses, text the build prints differently) are listed in the build's output, not failed: a suggestion about them can only be a report. Typst isn't involved, so the books render nothing differently.

- **An entry is a target**, as `books/lib/refs.typ` defines it: every heading, and every power or post-8th ability. Its text runs to the next target at the same or a higher level, so a class entry includes its levels and tables.
- **Text as printed**, as Markdown: paragraphs, emphasis, lists and tables (GFM pipe tables) kept, and references as `[text](<site URL>)`. A picture is a link, `[image: <alt>](…)` or `[figure](…)`: to its file, or, when the page builds it in (an inline SVG rune, a `data:` image), to its entry on the site. Retained text (`retained-colour`) and runes need a decision (below).
- **`kind`** comes from the component that rendered the entry: `heading`, `class`, `race`, `power`, `post-8th-ability`, `guild`, `feature`, `building`… It is what `search`'s `kind` filter uses.
- **`also_in`** lists the other books that print the same entry: shared content (#161) included by path, found by equal `text_hash`.

## How it is built

A new step after the site build, `scripts/rules-index.sh` (Python, `-I`, standard library only), from two Typst outputs it already has or can cheaply get:

1. **Text and site URLs from the site's HTML** (`build/site/<book>/<chapter>.html`). The site already places each target's `id` just before its heading or entry, and keeps headings semantic. So splitting a chapter's `<main>` at each anchor and converting the HTML to Markdown gives the entry as printed, with links already resolved to site URLs. This reuses the site's rendering instead of writing a second one.
2. **Kind and PDF page from `typst eval`** on each book's `main.typ`, which queries the anchors' metadata and the page counter at each one's location (`typst query` is deprecated). The anchors' metadata gets a `kind` (`anchor-in(book, title, kind: …)`, passed by each component). When a book has several targets with one slug, the nth record is the nth anchor, `slug~n` on the site, so each gets its own page, kind and link.
3. **References** come from the links in each entry's HTML. `refs_in` is their inverse.
4. **Search** needs nothing more: the server builds its BM25 index in memory at start-up from `entries.jsonl` (title boosted ×4, then `kind`, book and text). Titles and text are folded (Unicode NFKC, accents and curly quotes to plain letters) and stemmed with an English stemmer, so "Accurséd" finds "accursed" and "cured" finds "cure". Building it there means no serialised index format to keep in step between the build and the server.

`devbox run check` builds the index too, so a change that breaks it fails CI, and a schema (`scripts/schemas/rules-index-entry.schema.json`) validates every line. Under `STRICT`, it also fails on a target without an entry, a link it can't resolve, or a page record it can't match.

## Decisions to take
- **Retained text and runes.** Retained (blue) text could be marked as `<retained>…</retained>`, or left plain. A rune could be written as its glyph name, `[rune: F, Spirit Runes]`. Proposal: mark both, since an assistant can't see colours or fonts.
- **Size.** About 18 books × ~150 pages gives an estimated 10–15 MB of `entries.jsonl` The server holds it in memory (see [Chat server](chat_server.md#implementation)), which is comfortable, and the image grows by a few MB compressed.
