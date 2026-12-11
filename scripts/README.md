# Scripts

The build and maintenance scripts. Run them through Devbox (`devbox run <command>`, see `devbox.json`), which provides the pinned tools and fonts. Each script's header explains its options.

- `build.sh`: builds the books into `build/<book>.pdf` (`devbox run build`, `watch`).
- `site.sh`: builds the web site into `build/site/` (`devbox run site`).
- `env.sh`: settings `build.sh`, `site.sh` and `changes.sh` share (edition, date, font path, and the book list in the order of `books/_order.yaml`, checked to name every book).
- `generate.sh`: writes each book's `data/_files.yaml` (`devbox run generate`).
- `check-schemas.sh`: validates data files against their schemas (pre-commit and CI).
- `compare.sh`: compares rendered pages with another git ref (`devbox run compare`).
- `changes.sh` and `changes.py`: build PDFs with the rules changes since a release highlighted (`devbox run changes`).
- `new-book.sh`: starts a book from a source rulebook PDF: the folder, `book.yaml`, `main.typ`, the cover and its line at the end of `books/_order.yaml` (`devbox run new-book`; `COVER_NO_TEXT=1` renders page 1 without its text, for art drawn around the title).
- `source.sh`: prints a book's source PDF as compact text, page by page, or a map of its pages (`devbox run source`).
- `proof.sh` and `proof.py`: build a book and print the words that differ from the source pages it was transcribed from (`devbox run proof`).
- `targets.sh`: list the reference targets (slugs) of a book, for writing references (`devbox run targets`; see `books/lib/refs.typ`).
- `next-version.sh`: prints the next release tag (used by the release workflow).
- `pr-labels.sh`: prints the labels for a change, `book: <book>` per book it touches and `framework` for anything else (used by the Label workflow).
- `release-notes.sh`: prints a release's notes, its pull requests grouped by book and framework (used by the release workflow).
- `tool.sh`: runs a devbox-pinned tool from the git hooks.
