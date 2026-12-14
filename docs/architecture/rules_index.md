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

A set of JSON files, built in CI from one edition of the books, that holds everything the chat server answers with. The server reads the files and never runs Typst.

## What it holds

`index/<edition>/` (one folder per edition; see [Index publishing](index_publishing.md)):

| File | Contents |
| --- | --- |
| `manifest.json` | edition (`v26.12.1` or `upcoming`), commit, build time, schema version |
| `books.json` | the catalogue in `_order.yaml` order: folder, title, site URL, PDF URL, chapters with their sections (level 2–3 headings: title, slug, URL) |
| `entries.jsonl` | one line per target (`<book>:<slug>`): title, book, chapter, kind, text, site URL, PDF page, `refs_out`, `also_in`, `text_hash` |
| `refs_in.json` | for each target, the targets that refer to it, across every book |
| `search.json` | the serialised search index (below) |
| `glossary.md` | `GLOSSARY.md` as is |

- **An entry is a target**, as `books/lib/refs.typ` defines it: every heading, and every power or post-8th ability. Its text runs to the next target at the same or a higher level, so a class entry includes its levels and tables.
- **Text as printed**, as Markdown: paragraphs, emphasis, lists and tables (GFM pipe tables) kept, and references as `[text](<site URL>)`. Retained text (`retained-colour`) and runes need a decision (below).
- **`kind`** comes from the component that rendered the entry: `heading`, `class`, `race`, `power`, `post-8th-ability`, `guild`, `feature`, `building`… It is what `search`'s `kind` filter uses.
- **`also_in`** lists the other books that print the same entry: shared content (#161) included by path, found by equal `text_hash`.

## How it is built

A new step after the site build, `scripts/rules-index.sh` (Python, `-I`, standard library only), from two Typst outputs it already has or can cheaply get:

1. **Text and site URLs from the site's HTML** (`build/site/<book>/<chapter>.html`). The site already places each target's `id` just before its heading or entry, and keeps headings semantic. So splitting a chapter's `<main>` at each anchor and converting the HTML to Markdown gives the entry as printed, with links already resolved to site URLs. This reuses the site's rendering instead of writing a second one.
2. **Kind and PDF page from `typst query`** on each book's `main.typ`. The anchors' metadata gets a `kind` (`anchor-in(book, title, kind: …)`, passed by each component). A page number isn't something `typst query` returns, so one closing `metadata` per book lists `(anchor, page)` pairs, computed in `context` from `query(metadata)`. It lives in `refs.typ`, behind `sys.inputs.at("index", …)`, so ordinary builds don't change.
3. **References** come from the links in each entry's HTML. `refs_in` is their inverse.
4. **Search index:** a BM25 index over title (boosted ×4), `kind`, book and text, built in Python and serialised in the format the server's search library loads (MiniSearch's JSON, which is simple to write). Stemming is English (Porter). Setting terms from the glossary are kept unstemmed.

`devbox run check` builds the index too, so a change that breaks it fails CI, and a schema (`docs/architecture/schemas/entry.schema.json`) validates every line.

## Decisions to take
- **Retained text and runes.** Retained (blue) text could be marked as `<retained>…</retained>`, or left plain. A rune could be written as its glyph name, `[rune: F, Spirit Runes]`. Proposal: mark both, since an assistant can't see colours or fonts.
- **Size.** About 18 books × ~150 pages gives an estimated 10–15 MB of `entries.jsonl` per edition, and less gzipped. That is fine for static assets but too big to load whole into a Worker on each request. The server loads it lazily, per book (`entries/<book>.jsonl`), if measurement says so.
