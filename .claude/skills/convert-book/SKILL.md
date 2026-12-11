---
name: convert-book
description: Convert a Labyrinthe source rulebook (PDF) into a book under books/, a chunk at a time, tracked on the book's "new book" GitHub issue. Use when asked to start, continue or finish converting a book, e.g. "work on #51" or "next chunk of O-Insight".
---

# Converting a rulebook

Each rulebook to convert has a GitHub issue labelled `new book` that gives its source PDF. The issue body holds the **plan**: a checklist of chunks. One session does one chunk (or a few small ones), then commits, ticks the box and stops, so the next session can start cold from the issue: `/convert-book 51`.

The argument is the issue number. Without one, list the open issues (`gh issue list --label "new book"`) and ask which one.

## Keep it cheap

- Never open the PDF. `scripts/source.sh <book> <first>-<last>` prints the pages as compact text. Read at most about 8 pages per call, and only the chunk's pages.
- Table cells that span lines lose their rows in that text: a level number on a line of its own sits between the two lines of its cell. When it's unclear which row a line belongs to, look at the page: `scripts/source.sh --image <book> <page>` renders it (about as many tokens as its text).
- Read one existing example of each kind of file you write (a data file, its schema, a chapter), not the whole folder.
- Write a section's data files in one Bash call (several `cat > file <<'EOF'` blocks), not one tool call per file. Write table rows as one-line lists (`- [1, 26, 9, 0]`) or as `|`-separated lines turned into YAML by a shell loop.
- Don't read back what you wrote. The build, the schema check and `scripts/proof.sh` tell you what's wrong.
- Put state in the issue and in git, not in the conversation. When the chunk is committed, stop and suggest `/clear`.

The tools are on the PATH inside devbox. If a plain `scripts/…` call can't find `typst`, `yq` or `pdftotext`, use `devbox run <script> …` instead.

## Start a book (once per book)

1. `gh issue view <n>`. Read the source's cover: `pdftotext -f 1 -l 1 "$HOME/Nextcloud/Rulebooks/Labyrinthe/<Folder>/<File>.pdf" -`. The book's title is the cover's title. Its folder name is that title in kebab-case.
2. `git switch -c book/<book> origin/main`, then `scripts/new-book.sh <book> "<Title>" "<Folder>/<File>.pdf"`. It adds the book at the end of `books/_order.yaml`: move it if it belongs earlier (a series in reading order).
3. Check the cover. Make a thumbnail (`scripts/authoring.sh magick books/<book>/assets/cover.jpeg -resize 150x <scratchpad>/cover.jpg`) and Read it. It should be the art alone, with its title banner but no page border, logo or text. If it isn't (page 1 has no embedded art, or the strips are wrong), crop it from the page instead: `COVER_BOTTOM=<points> scripts/new-book.sh --cover <book>`, where `<points>` is how far down the page to cut. If the title is printed over the art (art drawn around it, like Cities and Wilds' map), render page 1 without its text instead: `COVER_NO_TEXT=1 scripts/new-book.sh --cover <book>`, and add `cover_background: true` to `book.yaml`, so the logo and title go back over the middle of the art.
4. Plan the chunks. Use `scripts/source.sh <book>` (the page map: each PDF page's printed number and first line) and the contents pages (`scripts/source.sh <book> 2-3`). Chunks are about 5–10 PDF pages: a chapter, or part of a long one. Each item gives the PDF pages and where the content goes:
   ```
   ## Plan
   - [ ] Introduction, Neuronics — PDF 3–5 → text/intro.md, text/neuronics.md
   - [ ] Classes: Psi-Master … Mystic — PDF 6–11 → data/classes/ (class-entry; needs life/skill columns)
   - [ ] Post-8th Table 1–6 — PDF 43–45 → data/post_8th/table_<n>/ (post-8th-ability, ability-table)
   - [ ] Index, Acknowledgements — PDF 57–60
   ```
   The source's own index of contents isn't transcribed: the book's index is generated. Name the components each chunk needs, and mark the ones that don't exist yet.
5. Add the plan to the issue body (`gh issue edit <n> --body-file …`, keeping what's already there). Commit the scaffold, push, and open a **draft** PR "Convert <Title> (#<n>)" with `Closes #<n>`.

## Each chunk

1. `gh issue view <n>`, then `git switch book/<book> && git pull`. Take the first unticked item.
2. `scripts/source.sh <book> <pages>`.
3. Map the content to what exists. Look at `books/lib/components.typ` (the `#let` lines) and `books/lib/schemas/` first:
   - Prose goes in `text/<chapter>.md`, with a `chapters/<chapter>.typ` that reads it with `prose()`, and the chapter goes in `book.yaml`. A chapter can mix prose and data.
   - Repeated entries (classes, abilities, statuses, tables) go in `data/<kind>/`, one YAML file per entry with the schema line first (see CLAUDE.md, "Data files"). Render a folder with `each-file`.
   - Post-8th abilities are one file each in `data/post_8th/table_<n>/` (`post-8th-ability.schema.json`), rendered per table with `ability-table(files, n)`, whatever the source's layout. Every ability has a `title`: the name written on the character card. Where the source prints a bare table with the name at the start of the description ("Vitae Perception – 10 second Y/N discern …"), that name is the title and the rest is the description. Where it gives no name, the title is a short name from the text's own words, and the text is the description; where the text is nothing but the name ("Repel Life 1/day"), leave the description out. `stats` holds its `Available To` and `Cost` as printed, and any other stat the source prints with it (`Max`).
   - Tables keep the source's layout: its titles, columns and rows (`titled-table`, a class's `tables` and `post_8th_tables`). Don't merge or reshape them: `proof.sh` can only check numbers that stay in the source's order.
   - Content of a kind that no component handles yet (spell-like powers with Range/Duration, skill tables, trees): add a schema and a component in `books/lib/` with a **generic** name, because other books will need it too (the neuronics, spells, miracles and evocations all have the same shape). Extend an existing schema with optional fields rather than copying it. Render the evolution books before and after (`devbox run compare`) to check you didn't change them.
4. Transcribe faithfully: keep the source's wording, numbers and order. Fix only unambiguous typos (spelling, doubled words). Check `GLOSSARY.md` first: setting terms like "exostance" or "held" aren't typos. Make the source's pointers to a section or an entry into references (CLAUDE.md, "References"): "see Stackable Glyphs on page 8" becomes `see [*Stackable Glyphs*](#stackable-glyphs)`, without the page number, and "Evaluate (see 'At the Sharp End')" links its `Evaluate` to `#at-the-sharp-end:evaluate`. `scripts/targets.sh <book> <regex>` finds a slug. A pointer to a book that isn't in the repository yet links to the folder name it will have. Collect real rules questions (suspect costs, contradictions, garbled text, `TO DO`) in one comment on the issue, as a checklist, each item quoting the exact text and page and proposing a reading.
5. `scripts/generate.sh` (for new data files), then `scripts/proof.sh <book> <pages>`. It builds the book and prints only the words that differ from the source. Fix the transcription errors. The rest is expected: your typo fixes, table headers repeated on each source page, and the source's running headings. Aim for about 97% or more matched. Below that, something is usually missing.
6. `git add` the new and changed files. Commit "<Title>: <chunk> (#<n>)": the hooks format the files and check the schemas. If a hook changes files, add them and commit again. Push.
7. Tick the item: `gh issue view <n> --json body -q .body > <scratchpad>/body.md`, change `- [ ] <item>` to `- [x] <item>` (e.g. with `sed -i`), then `gh issue edit <n> --body-file <scratchpad>/body.md`.
8. Say what you did and what the next chunk is, and suggest `/clear`.

## Delegating a chunk

Once a chunk's formats exist (a schema, a component and one finished example in the book), its transcription can go to a cheaper model: an Agent with `model: sonnet`. Do the first entry of every new kind yourself, and keep design, placement and rules questions. The brief gives the book, the PDF pages, the target files, the example file to copy, and the rules from "Each chunk" steps 2–5. It asks the agent to run `scripts/proof.sh` and report its summary line and anything left over, without committing. Then check the proof output yourself, look at the rendered tables (`pdftoppm -f <page> -l <page> -r 50 -png build/<book>.pdf …`), commit and tick the item.

## Finish a book

When every item is ticked: put the chapters in `book.yaml` in the source's order, with `index` before the acknowledgements. Run `devbox run check` (STRICT, so warnings fail, the site included), update the book's `README.md` (its data folders), and mark the PR ready (`gh pr ready`). Never merge it.
