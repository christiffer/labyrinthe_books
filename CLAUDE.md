# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains Typst source files for the Labyrinthe live role-playing game rulebooks. Each book is a folder under `books/`, and they all share `books/lib/`.

## Build Commands

The toolchain (pinned typst, pre-commit, Liberation fonts, poppler, yq, typstyle, yamlfmt, check-jsonschema, pagefind, libwebp and woff2 for the site's covers and fonts, python for scripts/changes.py) is managed by Devbox (`devbox.json`). ImageMagick and Ghostscript, which only authoring needs (book covers), have a Devbox project of their own, `scripts/authoring/`, so that CI doesn't install them: `scripts/authoring.sh <command> …` runs one (`devbox run magick …` for ImageMagick). Always build through Devbox so system fonts don't leak into the PDF:
```sh
devbox run build                       # all books -> build/<book>.pdf
devbox run build evolution-classes     # one book (the folder name under books/)
devbox run watch evolution-classes     # rebuild on change
devbox run site                        # the web site -> build/site/ (HTML pages, PDFs, search index)
devbox run site --serve                # build the site and serve it at http://localhost:1414
devbox run site --watch                # rebuild the pages on change, live reload at :3000 (no search or PDFs)
devbox run local [--no-build]          # everything on this computer: the site (:1414), Rules in chat (:8000/mcp), Suggestions in test mode (:8001)
devbox run check                       # pre-commit on all files + build everything and the site, STRICT=1 (warnings fail)
devbox run compare [ref]               # page-by-page diff of rendered PDFs vs ref (default origin/main)
devbox run changes [ref] [book…]       # books with rules changes since ref highlighted -> build/changes/ (default: latest full release)
devbox run generate                    # regenerate books/*/data/_files.yaml after adding/removing/renaming data files
devbox run product [--check]           # check docs/product/ and write its generated parts (--check: only report)
devbox run new-book <book> "<Title>" "<Folder>/<File>.pdf"   # start a book from a source rulebook
devbox run magick <args>               # ImageMagick, from scripts/authoring/ (not installed in CI)
devbox run source <book> [first-last]  # the source PDF as compact text (no range: a map of its pages)
devbox run proof <book> first-last     # build, then print the words that differ from those source pages
devbox run targets <book> [regex]      # the reference targets (slugs) of a book; shared ones marked (×n)
devbox run rules-index                 # the rules index for the chat server -> build/index/ (SITE_DIR: from a built site)
VERSION=1.0.0 DATE="Jan 2027" devbox run build   # override the cover edition and date
```
`scripts/build.sh` does the actual work. Every `books/<book>/main.typ` is a book, and Typst runs with the repository root as `--root`. `scripts/env.sh` holds what it shares with `scripts/site.sh` and `scripts/changes.sh` (edition, date, font path, book list, and `compile_books`, which compiles several books at once). The books come in the order of `books/_order.yaml`, a list of groups (`group`: its name, `books`: its books; the site lists the books under their group's name, #490), which must name every book once: a missing or unknown one fails every build.

`scripts/compare.sh` builds a base ref in a temporary worktree and compares rendered pages. Use it to confirm that a restructuring change renders identically ("No rendered changes"). If you renamed a book, set `RENAMED="old=new …"` so the old and new PDFs are paired up. With `HEAD_DIR` it compares PDFs already built (as CI does with those of `check`) instead of building the working tree again; see its header.

`scripts/changes.sh` builds the "changes" PDFs (#24) for readers: added text in blue, removed text struck through in blue, a blue bar in the margin beside each change (not red, which is the theme's heading colour), and a list of the changed pages after the cover. `scripts/changes.py` diffs the sources word by word against the base ref (data YAML, `text/*.md`, the prose lines of `chapters/*.typ`) and writes a marked copy of `books/` to a temporary root: deletions wrapped in U+E001…U+E002, insertions in U+E003…U+E004, markup kept outside the marks. Removed data files are put back, marked as deleted. Text that only moved (a file renamed or split, a copy replaced by an include line) is compared with where it was, so only its changed words are marked. A guild that now prints its church's Divine Guidance text (`faith`) in place of its own has the two compared. `books/lib/changes.typ` renders the marks with regex show rules, enabled by `--input changes=<base>`, so ordinary builds are untouched. Typst code changes aren't marked.

CI: `.github/workflows/check.yml` runs `devbox run check` on PRs and on pushes to main, plus `compare` against the base branch on PRs. Every step builds with the same `VERSION`, `DATE` and `SOURCE_DATE_EPOCH`, so the site (`PDF_DIR`) and `compare` (`HEAD_DIR`) reuse the PDFs `check` built. The result is posted as a single PR comment (marker `<!-- pdf-compare -->`) that is updated on each push. It links each changed book (`build/compare/changed.txt`) to its PDF and changes PDF, which the `pdfs` job uploads unzipped (`<book>.pdf`, `<book>-changes.pdf` artifacts) so they open directly. It also uploads the site as the `site` artifact, and on PRs the changes PDFs against the base branch as `changes`: those of the changed books, or of every book when the PR touches the change-marking code (`scripts/changes.*`, `scripts/env.sh`, `books/lib/`, the toolchain). `release.yml` publishes a GitHub release with every book attached (`<book>-<version>.pdf`), each book's changes since the last full release (`<book>-<version>-changes.pdf`) and the zipped site (`site-<version>.zip`), and its `pages` job deploys that site to GitHub Pages (https://christiffer.github.io/labyrinthe_books/; not for pre-releases). Versions are CalVer `vYY.MM.N` (N = release within the month). A full release is a signed-off edition; until the changes on main are signed off, releases are pre-releases (`vYY.MM.N-rc1`, `-rc2`, …), and `scripts/previous-release.sh` makes each one's changes PDFs and notes cover everything since the last full release. The first of those is the original edition: every book as first transcribed, on a commit off main that `scripts/original.sh` makes from the commits in `scripts/original.yaml`. The release notes (`scripts/release-notes.sh`) group the merged PRs under each book and Framework, by the `book: <book>` / `framework` labels that `label.yml` adds to every PR (`scripts/pr-labels.sh`); a PR without them is grouped by its merge's diff, and a PR that closes a request filed through Suggestions credits its contributor ("suggested by <name>"). `take-up.yml` turns a `/take-up` comment on such a request into a draft PR on `suggestion/<issue>` (`scripts/take_up.py`, #565). Run the workflow on main (`gh workflow run release.yml`; `-f prerelease=false` for a full release) to tag the next version automatically (`scripts/next-version.sh`), or push a `vYY.MM.N` tag by hand.

## Architecture

```
books/
  lib/                     shared by every book
    book.typ               book() template, book-index(), load-book(), book-pdf()
    components.typ         rendering components for data files
    index.typ              pins the in-dexter version; re-exports index, make-index
    markdown.typ           pins the cmarker version; prose() renders Markdown fields
    changes.typ            renders change marks in a changes PDF (scripts/changes.sh)
    theme.typ              the Labyrinthe look (#93): colours, fonts, display(); the site's theme.css
    schemas/*.schema.json  JSON Schema per data type (class, ability/cost/level table) and book.yaml
    site.css               the web site's stylesheet
    assets/labyrinthe.jpeg   the logo (labyrinthe.png: without its white ground, over cover art)
  site.typ                 the web site: every book as HTML (Typst bundle export)
  _order.yaml              the books in groups, in order (site, full build); must list every book
  <book>/
    book.yaml              title, cover, chapter order (read by the PDF and the site)
    main.typ               `#book-pdf("<book>")`: renders book.yaml as the PDF
    chapters/*.typ         prose chapters; they load data from ../data/
    data/<kind>/*.yaml     data rendered by components (one file per entry)
    data/<kind>/_order.yaml  optional: explicit order for that folder (must list every file)
    data/_files.yaml       GENERATED list of each folder's files in book order (scripts/generate.sh)
    assets/                cover art etc.
```

`books/`, `books/lib/`, `books/lib/schemas/`, `books/lib/fonts/`, each book, `scripts/`, `chat/` and `.github/workflows/` have a short `README.md` saying what the folder is for. Update it when you add, remove or repurpose something it lists.

### Paths
- Import the shared lib with root-relative paths: `#import "/books/lib/components.typ": class-entry`.
- Inside a book, use relative paths: `yaml("../data/costs/any.yaml")`, `image("assets/cover.jpeg")`.
- In `book.yaml`, `cover` is relative to the book's folder (`cover_background: true` makes it the cover page's full-page background, the logo and title over its middle), and `chapters` names files in `chapters/` (without `.typ`), plus `index` for the index chapter.

### Auto-included data folders
Typst can't list directories, so `scripts/generate.sh` writes `books/<book>/data/_files.yaml`. It maps every data folder (`"costs"`, `"races/elves"`, …) to its files as root-relative paths, in natural-sort order (`table_2` before `table_10`) or in the order of the folder's `_order.yaml`. Chapters read it with `yaml("../data/_files.yaml")` and the helpers in `books/lib/data.typ`:
- `each-file(files, folder, render, separator: ..)` renders every file in a folder, e.g. `#each-file(yaml("../data/_files.yaml"), "multiclass_options", class-entry, separator: pagebreak())`.
- `data-files(files, folder)` returns the paths, and `load-data(path)` loads JSON or YAML.

So adding a class means adding a file to `data/multiclass_options/` and running `devbox run generate`. The pre-commit hook and CI catch a stale `_files.yaml`, and `_order.yaml` must name every file, so a stray file fails loudly.

### Data files
- YAML, one file per entry. Prose fields (descriptions, notes, ability text) are **Markdown**, rendered with `prose()` from `books/lib/markdown.typ` (cmarker with smart quotes and raw Typst off). Write long prose as `|-` block scalars. A single newline is a soft break, so end a line with `\` for a line break, and leave a blank line for a new paragraph. Escape a line that starts with `+ `, `- `, `* `, `#` or `1. ` (`\+ 1 NAC`), or Markdown makes it a list or heading. A glyph in one of the build's fonts (a rune) is `<glyph font="Spirit Runes">F</glyph>`, with `shape="triangle"` to draw it in a triangle (Rune of Power).
- Values that aren't prose are structured fields: `cost` (an integer, or a string for notation like `"40*"`, `"+50"`, `"30/10"`), `table`, `max`, `life`, `index`.
- Levels are lists: `levels: [{level: 1, life: "30/10", description: …}]`. Cost-table `costs` are a list of the level 1, 2, … costs.
- Each file's first line declares its schema, for editors (yaml-language-server) and for `scripts/check-schemas.sh` (pre-commit and CI): `# yaml-language-server: $schema=../../../lib/schemas/class.schema.json`. Copy it into new files; a file without one isn't validated.

### Shared lib
- `book(title:, cover:, version:, date:)`: a show-rule template. It sets up the page, text, cover page, heading styles and table of contents. `version` and `date` default to `sys.inputs`.
- `book-index()`: the Index chapter. A book places it with `index` in its `book.yaml` chapters.
- `load-book(name)` reads `books/<name>/book.yaml` and includes its chapters; `book-pdf(name)` renders it with `book()`, a page break between chapters.
- `components.typ`:
  - `ability-table(data, n)`: a post-8th ability table (Title, Description, Available To, Cost), the one style every book's post-8th tables use. Every row is a post-8th ability (`{title, id?, index?, stats, description?}`, `post-8th-ability.schema.json`, the one schema for post-8th abilities in every book): its title (the name on the character card) is in bold in the first column, its description beside it (a dash for an ability the source gives only a name), then its `Available To` and `Cost` stats (a cost may break before `(` and after `/`; a title word too wide for its column hyphenates), and a stat with a list (one Available To and Cost per class) gets a row per item beside one title and description. It indexes each row under its title, or its `index` term.
  - `race-table(data)`: a race's post-8th table (`{title, prerequisite?, entries}`, entries as in `ability-table`), headed "Tribal Table 1 (0pts)".
  - `class-entry(data, body: none)`: a full class: title, `background`, description, levels, `versions` or `tables`, `notes`, `post_6th`, `post_8th` and `post_8th_tables`. With an `at_8th` section it prints the finished 8th-level character in place of the by-level tables (see "Classes at 8th level"). `body` is content a chapter prints as part of the class.
  - `by-level-entry(path)`: the by-level tables of the class file at a root-relative path, headed "Assassin by Level", for Evolution (Classes).
  - `life-scales-at-8th(files, folder, title)` and `life-scales-by-level(title, appendix, paths)`: a specialist book's life scale appendix (8th-level life only), and the same scales in full, for Evolution (Classes) (see "Classes at 8th level").
  - `titled-table(data, label: false)`: a table as printed (`{title?, note?, columns, rows}`, rows as lists of cells), for class tables whose columns vary between books (life, skills, ability trees).
  - `level-table(levels)`: a level-progression table (`[{level, life?, description?}]`).
  - `cost-table(data)`: a multi-class cost table (`{title, options: [{class, costs, notes?}]}`).
  - `power-entry(data)`: a neuronic ability, spell, miracle or evocation (`{title, stats, description}`): its stats (Range, TBLP, Duration, …) two to a row above the description.
  - `prose-with-powers(text, heading-level: 4)`: Markdown prose in which a line `<!-- power: /books/<book>/data/….yaml -->` renders that power file with `power-entry` (shared content), e.g. Divine Guidance's churches, whose denominational miracles Words From Above owns.
  - `feature-entry(data)`: a titled entry with an optional prerequisite line under its title, in red italics, and a description (`{title, prerequisite?, description}`, `feature.schema.json`), e.g. a Cities and Wilds archetype.
  - `levelled-entry(data)`: an entry built up in levels, e.g. a Capital Building (`{title, stats?, description?, levels: [{level, score?, score_note?, description?, stats?}]}`): its stats (Council Member, Required Stat) in italics under the title, then each level headed "Level n - score", with its description and its stats (Effect, Upgrade) as labels beside their values.
  - `stat-entry(data)`: a building, ship or troop (`{title, note?, subtitle?, stats?, description?}`): a note in red italics ("Requires 2 squares"), an unlabelled line (a troop's "3/3 - Spiritual"), its stats (Creation Cost, Upkeep, …; Crew, Starboard Flank, …) one to a line, then its description. Stat values are Markdown.
  - `guild-entry(data)`: a guild, church or faction (`{title, faith?, officers?, description?, retained?, sections?}`, `guild.schema.json`): for a church, `faith` names its Divine Guidance file, whose essentials (`faith-essentials`: the lines under its title, its Prerequisites, Restrictions, Membership, Miracle List, Denominational Miracle and Ethos) print first, with a pointer to the whole church or faith; the officer lines under its title ("Guild Head …"), then its sections in order, each a red label (PRE-REQUISITES, ETHOS, Guild Benefits; not a heading, since every guild has them) with a description, a table (a miracle list, a guild status table), `benefits` (a Tier | Benefits table) and `powers` (a denominational miracle, as `power-entry`; or the root-relative path of another book's power file, shared content). `retained: true` on the entry, a section or a benefit row prints it in the source's blue (`retained-colour`).

### Classes at 8th level (#600)
Characters start at 8th level, so a standard class's page shows the finished 8th-level character, and Evolution (Classes) prints its by-level tables, for characters multi-classing into it. Both are in the class's one file:
- `at_8th` is written by hand: `life` (`"47/16"`), `life_race`, `power` (`mana`, `spirits`, `earthpower`), `dexterity_ac`, `other_stats`, `max_ac`, `armour`, `shield`, `weapon_skills`, `abilities`, `skills`, `specialist_skills` and `notes`, all optional: leave out what the class doesn't have. Uses per level are totals at 8th, rounded down ("1/3 levels" is "2/day").
- `skills` has an item per slot of a skill with a skill level (scout skills): `{skill: Disguise, level: 3}`, or `{choose: Standard skill, level: 6}` for one the player chooses. The level is 9 minus the level the skill is gained at.
- Each by-level table in `tables` is marked `by_level: true`. Its title, `note` and rows move to Evolution (Classes); its `after` text (armour rules, ability descriptions) stays on the class's page, as do the tables without the mark (e.g. Warrior Specialist Skills). A footnote that only explains the by-level table goes in its `note`. A class's `levels` are by-level as they are.
- Evolution (Classes) takes every class with an `at_8th` section (`at-8th-classes` in `books/lib/data.typ`), so nothing is listed there. The class's page and its by-level tables point at each other (`evolution-classes:assassin-by-level`).
- A class kept as loose tables between Markdown (Warlock, Druid) becomes a class file in the same place: its by-level tables go under `tables`, and the chapter replaces its heading and tables with `class-entry`, passing the text and other tables that follow as `body`, as the Wizard does in `books/wizards-grimoire/chapters/intro.typ`.
- The life scales (`data/life_scales/`, `data/appendices/life_scales/` in At the Sharp End) are kept in full in their own book, whose appendix prints the 8th-level column. Evolution (Classes) prints them whole in `chapters/life_scales.typ`, which names each file: add a new one there. A rule about a scale goes in its `note` or `after`, so that both books print it.
- `scripts/check-at-8th.sh` (pre-commit and CI) fails if life, dexterity AC, power or a skill level doesn't match the by-level tables.

### References (#36)
`books/lib/refs.typ`. Every heading, and every power or post-8th ability, is a target with the label `<book>:<slug>`: the book's folder name, and the title in lower case with each run of other characters than letters and digits made a hyphen (`Stackable Glyphs` → `wizards-grimoire:stackable-glyphs`, `+3 Skill Levels` → `at-the-sharp-end:3-skill-levels`, `Table 3 (250pts)` → `table-3-250pts`). A post-8th ability with an `index` term is a target under that term instead of its title.
- In Markdown prose, a reference is a link to `#<slug>` (same book) or `#<book>:<slug>` (another book): `see [*Stackable Glyphs*](#stackable-glyphs)`, `[Evaluate](#at-the-sharp-end:evaluate)`. In a chapter, `#xref("<book>:<slug>")[text]`.
- On the site every target is also an empty `<div id="<slug>" class="anchor">` before its heading (or in its post-8th row), so a link to `<page>.html#<slug>` stays valid from one edition to the next (Typst's own `loc-n` ids change). Each target's metadata has a `kind`: `heading`, `post-8th-ability`, or the entry a component rendered, which it gives as its heading's `supplement` (`heading(level: 2, supplement: [power])`, one of `entry-kinds` in `refs.typ`). The rules index (`scripts/rules-index.sh`, #504) reads both.
- It prints its text as written. It is a link when the target is in the document: the same book in a PDF, any book on the site. In a PDF, a reference within the book is followed by the target's page: "see *Stackable Glyphs* (p. 23)". A reference to another book in a PDF, or to a book not in the repository yet, is plain text, and becomes a link when the book arrives.
- A reference to a book in the document with no such target fails the build (a typo, a renamed heading): a book's PDF checks its own references, and the site (so `devbox run check`) checks them all. So does a slug that two targets in one book share.
- `scripts/changes.py` keeps a link's `](#…)` outside its change marks.

Writing references:
- **When:** whenever text points the reader at another section, entry or table ("see Teleport above", "as per the Incineration spell", "(see *Stackable Glyphs*)", "Evaluate (see 'At the Sharp End')"), in a conversion or a content change. Link the words that name the target, and leave the rest of the wording as it is: "above"/"below" and a book's name stay. The source's page numbers ("on page 8", "(page 86)") go, because the PDF prints the right page itself.
- **Finding the slug:** `devbox run targets <book> [regex]` lists a book's targets and marks the shared ones `(×n)`. Pick the target the source means, not just one with a matching name: "the Tell Strength spell listed above" in Bronze magic is the Bronze one.
- **A shared title:** give the entry you mean an `id:` of its own (the line after `title:`, in any power, post-8th ability, class, race or status file), e.g. `id: bronze-tell-strength`, and reference that. A heading takes one as a label: `== Cold Rage <cold-rage-skill>` in a chapter, and in Markdown the heading written as HTML, `<h2 id="cold-rage-skill">Cold Rage</h2>` (cmarker ignores `{#id}`). It renders the same.
- **Another book:** use its folder name, `#en-garde:rovfugr`. For a book not in the repository yet, use the folder name it will get (its title in kebab-case) and your best guess at the slug. It prints as text until the book arrives, and then the build tells you if the guess was wrong.
- **Leave as text:**
  - a pointer to a whole book ("see Words from Above") with no section to point at;
  - a pointer outside the rulebooks: add it to that publication's issue (the Handbook #100, the Almanac #101, the Manufacturers' Guide and makes system #102, the forums and wiki #103, Divine Guidance #104, World of Primus #105, the Companion #106), or open one for a publication that has none;
  - one with no target to pick: the name is ambiguous or missing, or only "above", "this book" or "the tables ability" says where. Add it to #107; rewording it to name the target is a content change, not something to do in passing.
- **Use YAML quotes** when a value would start with a link: `description: '[Cold Rage](#en-garde:cold-rage-skill) (as per …)'`. A plain YAML value can't start with `[`.
- **Check:** build the book (`devbox run build <book>`) for references within it, and `devbox run site` for references to other books.

### Shared content (#161)
When two books print the same text, one file holds it and the other books include it by its root-relative path. The file stays in its owner's folder, the book the rule or background belongs to, e.g. `#prose-from("/books/evolution-races/text/baronial_other_races.md")` or `#race-entry(yaml("/books/evolution-races/data/races/baronial/blauz.yaml"))` in a Dominion of the Circle chapter. No symlinks: `scripts/generate.sh` skips them, and git can check one out as a plain text file. A reference (#36) comes first when a pointer will do. Share text only when both books must print it in full: a reference to another book is plain text in a PDF.
- **In a chapter**, print another book's file with `#prose-from("/books/<owner>/text/….md")` (or `prose-from(path, field: "background")` for a data file's field), and put `#shared-from(path)` before any other component that renders one (`#shared-from(path, after: 1)` when it renders a whole entry, e.g. a class). It marks the content as shared for the rules index (#555), whose entries then list every book that prints it.
- **Inside a data file or Markdown text**, where a chapter can't call `read`: a line `<!-- include: /books/<owner>/text/….md -->` in a prose field is replaced by that file's text, and `<!-- include: /books/<owner>/data/….yaml#description -->` by that field of a data file (`prose()` in `books/lib/markdown.typ`). Each book keeps its own heading or run-in title above the line. In YAML, put the line in a `|-` block: on a plain line the colon in `include:` breaks the YAML. A post-8th table's row (`ability-table`, `race-table` entries) can be the path of another book's ability file, to print the whole ability.
- **Background mixed with rules:** in a class or race file, put the background in its `background` field (printed before the description) and the rules in `description`; another book prints just the background with `#prose-from("/books/<owner>/data/….yaml", field: "background")`. In Markdown text, split the background into a file of its own that both books include.
- **Choose one wording first.** Copies from different source books usually differ ("Rodic"/"Rodric", "TBLP"/"tblp"), so sharing changes at least one book's words. That's a content change, for an issue and a content PR, not a framework PR.
- **Links in a shared file** resolve in the book that includes it. `#<slug>` must be a target in every book that includes the file, or that book's build fails. For a target only the owner has, write `#<owner>:<slug>`: on the site it's a link, and in another book's PDF it prints as text.
- **Targets:** an included heading or entry becomes a target of the including book too (`<book>:<slug>`). It can clash with one of the book's own titles, and a reference to that slug then fails the build. Give one of them an `id:` or label (see "A shared title" above).
- **Changes:** CI's compare renders every book, and `scripts/changes.py` marks the shared file in every book that includes it, and an include line added or removed shows as the text it includes, inserted or deleted. `scripts/pr-labels.sh` adds a `book:` label for each book whose files (`.typ`, `.md`, `.yaml`) name a changed file's path, or whose `.typ` files name, for a data file, its book's `data/_files.yaml`.

### Web site (#20)
`books/site.typ` renders every book as HTML with Typst's experimental bundle export (`--features html,bundle`): `index.html`, `<book>/index.html` (cover, PDF link, chapters) and one `<book>/<chapter>.html` per chapter, with a sidebar of all books, the current book's chapters and the current chapter's sections (its level-2 headings, found between markers around the chapter's body). It goes through `load-book`, so a new book appears without changes. It doesn't use `book()`: headings stay semantic. Site-only show rules unwrap `align` and `columns`, drop page breaks, turn `grid` into a CSS grid and put each `table` in a `div` that scrolls it on a narrow screen (the page is one centred column, 48rem at most, and every table is as wide as the text); anything else HTML export can't lay out is dropped with a "was ignored during HTML export" warning, which fails `STRICT=1`. Wrap such content in `html.frame` (an SVG) behind `context if target() == "html"`, as `cipher-table` does, rather than changing the PDF. The index chapter isn't on the site: Pagefind full-text search replaces it.

Rules in chat (#509): with `CHAT_URL` (`scripts/site.sh`; in a release, the repository variable `CHAT_URL`) the site also has `chat.html`, which says how to connect a chat assistant to the books (`books/lib/site/chat.md`), linked from the sidebar and the landing page. Without it there is no such page.

Suggestions (#564): with `SUGGEST_URL` (likewise; the repository variable `SUGGEST_URL`, full releases only) every target's anchor on the site holds a "Suggest an edit" link to `<SUGGEST_URL>?ref=<book>:<id>&edition=<version>` (`books/lib/refs.typ`; a heading with its own label has one, on the label), named for its passage for screen readers, which search and the rules index leave out. `devbox run check` builds it with a dummy address and fails without the links (`--chat-check`).

Chapter contents (#111): under the current chapter in the sidebar, each level-2 heading lists its level-3 headings in a list that opens and closes (`<details>`), as deep as the PDF's table of contents. On a narrow screen, where the sidebar is behind the menu, the same contents follow the chapter's title in a closed "Contents" box, which search ignores.

Page weight (#172): Typst writes the covers and the theme's fonts at full size, and `scripts/site.sh` replaces them with WebP copies of each raster cover (`cover-300/600/900.webp`, which the pages offer as a `srcset`) and WOFF2 fonts. `site.typ` names those only when `site.sh` passes `--input cover-widths=…` and `woff2=1`; `--watch` serves the originals. The search script loads with `defer`, so it doesn't hold up the page.

### Dependencies
`@preview/in-dexter:0.7.2` for the index. Import it only through `books/lib/index.typ`.
`@preview/cmarker:0.1.10` for Markdown prose. Import it only through `books/lib/markdown.typ`.

### Theme (#93)
`books/lib/theme.typ` is the look, taken from the Cities and Wilds rulebook: its red (`accent`, `#951e12`) for headings, the cover title and table header rows (`header-fill`), black text in Alegreya, and chapter and entry titles in Germania One capitals and small capitals (`display()`), the nearest free face to the source's commercial CC Prince of Darkness. The fonts are OFL files in `books/lib/fonts/`. `book.typ` and `components.typ` take every colour and font from it, and `books/site.typ` writes it out as the site's `theme.css` (`@font-face` rules and CSS variables that `site.css` uses), so a change there restyles the PDFs and the site together.

## Typst Conventions

- Keep content and styling separate. Styles live in `books/lib/book.typ`, colours and fonts in `books/lib/theme.typ`.
- Use data files for repetitive content like class abilities.
- Encapsulate reusable layouts in `books/lib/components.typ` (kebab-case names).
- Use labels and references (`<label>`, `@label`) for cross-references.

## Converting a rulebook

Source rulebooks are PDFs outside the repository: a book's `book.yaml` names its PDF in `source`, relative to `$LABY_SOURCES` (default `~/Nextcloud/Rulebooks/Labyrinthe`). They are © The Labyrinthe Club Ltd.: never commit them. Each rulebook to convert has an issue labelled `new book`, and the `convert-book` skill (`.claude/skills/convert-book/SKILL.md`) is the procedure: a plan of chunks on the issue, then one chunk per session, transcribed from `devbox run source` text (never by reading the PDF) and checked with `devbox run proof`. One branch (`book/<book>`) and draft PR per book.

`GLOSSARY.md` lists setting terms and names that look like typos or inconsistencies but are right ("exostance", "held", "Commisant", "Weregild"). Check it before fixing a word or raising it as a rules question, and add to it when a question settles one.

## Product architecture

`docs/product/` is the product architecture: everything built for Labyrinthe as a hierarchy of products and features, one page each, named by FQN (`labyrinthe::<product>::<area>::<feature>…`, folders following it: the rulebooks are `labyrinthe::books` in `docs/product/books/`, the product architecture itself `labyrinthe::architecture`): overview, user stories, business rules, Uses, Depends on and Used by. It is non-technical, written for a product's users and its product owner (for the books, players and the rules committee), and drives the technical design: no file formats, tools, commands or code (those belong here and in the folders' READMEs). It covers what exists and what is planned. Each page starts with YAML front matter (`fqn`, `title`, `status`, `uses`, `depends_on`, and `order` for a feature's sub-features), validated against `docs/product/page.schema.json`; you write it and the Overview, User stories and Business rules sections, and `devbox run product` (`scripts/product.sh`, the pre-commit hook) writes the rest: the header table, the Uses, Depends on and Used by links and the feature tree. It also checks that each `fqn` matches its page's path, that every feature named has a page, that Depends on has no cycle, and that stories ("- As a …, I want …, so that ….") and rules (numbered) keep their form. CI runs it with `--check` as a step of its own. Planned work is grouped into milestones, listed in order in the front matter of the Milestones page (`labyrinthe::architecture::milestones`, `milestones`: `id`, `title`, `summary`), which also lists what each one adds and changes. A planned feature has `status: planned` and its `milestone`; a feature that a later milestone changes lists it in `planned_changes` and marks the changed business rules "*Planned in <milestone title>:*". The script checks that a feature relies only on what exists or is planned in its own or an earlier milestone (or one it lists in `planned_changes`), and that marks and `planned_changes` agree. When a milestone is delivered, its pages become `existing` and its marks go, in the same PR. When you add or change something a stakeholder would notice, update its feature's page, add a sub-feature rather than overloading a page.

## Task Tracking

Tasks live in GitHub Issues (`gh issue list`, `gh issue view <n>`). Issue #15 tracks the framework revival and lists the phases in order.

- Framework work (layout, data format, auto-generated chapters, CI) uses the content **as it is**. Restructuring PRs should produce page-identical PDFs.
- Rules-content problems (typos, wording, suspect values, `TO DO`s) go in an issue: the content pass (#14) is closed, so add them to an open issue on the same subject or open one. Don't fix them in framework PRs.
- Some data files were generated during the conversion rather than transcribed from the source rulebooks. Treat data files that no chapter references as suspect, and ask before including them.

## Chat server (#505)

`chat/` is Rules in chat's MCP server (Python, MCP SDK), which answers players' assistants from the rules index (`devbox run rules-index`, #504). It has its own Devbox project (`devbox run --config chat test`, `serve`), tests against a made-up index in `chat/tests/fixtures/` (never the rules' own text: `chat/` is code), and its own workflow, `chat.yml`. See `chat/README.md` and `docs/architecture/` (#503).

## Licensing

The rulebook content (each `books/<book>/` folder and `books/lib/assets/`) is © The Labyrinthe Club Ltd., all rights reserved. The code (scripts, `books/lib/`, schemas, site, CI) is GPL-3.0-or-later. See `COPYRIGHT.md`. Keep new files on the right side of that split: rules content in a book's folder, reusable code in `books/lib/`.

## Pre-commit Hooks

Pre-commit hooks run automatically on commit:
- YAML validation and formatting (`yamlfmt`, which keeps key order; config in `.yamlfmt.yaml`)
- Schema validation of data files (`scripts/check-schemas.sh`)
- Each class's at-8th-level section against its by-level tables (`scripts/check-at-8th.sh`)
- Typst formatting (`typstyle`)
- JSON validation and formatting (schemas and tool settings)
- Trailing whitespace removal
- End-of-file fixing
- `scripts/generate.sh` regenerates `books/*/data/_files.yaml` (commit the result)
- `scripts/product.sh` checks `docs/product/` and rewrites its generated parts (commit the result)

The local hooks run the devbox-pinned tools through `scripts/tool.sh`, which falls back to `devbox run` outside the devbox shell.

Run manually with: `pre-commit run --all-files`
