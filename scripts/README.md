# Scripts

The build and maintenance scripts. Run them through Devbox (`devbox run <command>`, see `devbox.json`), which provides the pinned tools and fonts. Each script's header explains its options.

- `build.sh`: builds the books into `build/<book>.pdf` (`devbox run build`, `watch`).
- `site.sh`: builds the web site into `build/site/` (`devbox run site`), with WebP copies of the covers and WOFF2 fonts in place of the originals (#172).
- `env.sh`: settings and helpers `build.sh`, `site.sh` and `changes.sh` share (edition, date, font path, the book list in the order of `books/_order.yaml`, checked to be a list of groups that names every book once, and compiling several books at once).
- `generate.sh`: writes each book's `data/_files.yaml` (`devbox run generate`).
- `product.sh` and `product.py`: check the product architecture pages (`docs/product/`) against `docs/product/page.schema.json` and each other, and write their generated parts from their front matter (`devbox run product`; `--check` in CI and only reports).
- `check-schemas.sh`: validates data files against their schemas (pre-commit and CI).
- `compare.sh`: compares rendered pages with another git ref (`devbox run compare`). CI passes it the PDFs the check built (`HEAD_DIR`).
- `changes.sh` and `changes.py`: build PDFs with the rules changes since a release highlighted (`devbox run changes`).
- `new-book.sh`: starts a book from a source rulebook PDF: the folder, `book.yaml`, `main.typ`, the cover and its line at the end of the last group in `books/_order.yaml` (`devbox run new-book`; `COVER_NO_TEXT=1` renders page 1 without its text, for art drawn around the title).
- `typeset-cover.sh`: renders a book's typeset cover, `assets/cover.typ`, to `assets/cover.svg`, for a book whose source has no usable cover (The Land of the Seven Winds).
- `authoring.sh`: runs a tool that only authoring needs, ImageMagick (`magick`, also `devbox run magick`) or Ghostscript (`gs`), for book covers. They are pinned in `authoring/`, a Devbox project of their own, rather than in `devbox.json`, so that CI doesn't install and cache them (#99). Update them there: `devbox update --config scripts/authoring`.
- `source.sh`: prints a book's source PDF as compact text, page by page, or a map of its pages (`devbox run source`).
- `proof.sh` and `proof.py`: build a book and print the words that differ from the source pages it was transcribed from (`devbox run proof`).
- `chat_probe.py`: probes the chat server (Rules in chat, #510) as an assistant would: opens an MCP session, lists the books, searches and reads a known entry, each within 2 seconds, and reads the edition it serves (none fails the probe). Always prints its result as JSON. Used by the `chat-probe.yml` workflow.
- `chat-issue.sh`: finds or opens the chat monitoring's issues: the service-levels issue (the oldest open one) and outage issues (reopening one closed within 24 hours). Used by `chat-probe.yml` and `chat-report.yml`.
- `rules-index.sh` and `rules_index.py`: build the rules index into `build/index/` (`devbox run rules-index`; `check` builds it from its site): every reference target as an entry with its text as printed (Markdown, from the site's HTML), its kind, site link and PDF page (from `typst eval`), and the references to and from it, for the chat server (#504, Rules in chat). `schemas/rules-index-entry.schema.json` is the schema of an entry, which every entry is checked against. `source_map.py` adds the source map (`sources.json`, schema `schemas/rules-index-sources.schema.json`) and a copy of the sources (`sources/`), for suggestions (#559).
- `targets.sh`: list the reference targets (slugs) of a book, for writing references (`devbox run targets`; see `books/lib/refs.typ`).
- `next-version.sh`: prints the next release tag (used by the release workflow).
- `pr-labels.sh`: prints the labels for a change, `book: <book>` per book it touches (or whose chapters include a file it changes, #161) and `framework` for anything else (used by the Label workflow).
- `release-notes.sh`: prints a release's notes, its pull requests grouped by book and framework, crediting "suggested by <name>" for a pull request that closes requests filed through Suggestions (used by the release workflow).
- `take_up.py`: Take-up (#565): reads a request only from an issue the suggestions bot opened and no one else has edited, refuses a change to anything but a book's data or text that the edition's source map names, and applies it to a checkout's files field by field (a three-way word merge where main has changed; on an overlap main's wording stays and the change is listed for the pull request, "needs reconciling"). Run by the `take-up.yml` workflow through the chat project (`devbox run --config chat take-up`), whose YAML writer it shares; `tidy` fixes trailing whitespace and file ends as the hooks would, and `credit` (standard library only) gives the release notes their "suggested by" and "reported by" names, which can't link or mention. Tested in `chat/tests/test_take_up.py`.
- `tool.sh`: runs a devbox-pinned tool from the git hooks.
