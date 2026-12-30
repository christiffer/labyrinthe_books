# Labyrinthe Rulebooks

The source of the rulebooks for [Labyrinthe](https://www.labyrinthe.co.uk/), a live role-playing game. The books are written in [Typst](https://typst.app/), a modern typesetting system, and built as PDFs and as a web site.

To read the books, download the PDFs from the [latest release](../../releases/latest). Until the changes since are signed off, that is the original edition: each book as first transcribed from its source. The [pre-releases](../../releases) have the books with every change since, and a "changes" PDF per book with those changes highlighted, for review.

## Repository Structure

*   `books/`: one folder per rulebook.
    *   `books/evolution-classes/`: "Evolution (Classes)".
    *   `books/evolution-races/`: "Evolution (Races)".
    *   Each book has a `book.yaml` (title, cover and chapter order), a `main.typ` that renders it as a PDF, `chapters/` (the text) and `data/` (tables and class data). Chapters such as the multiclass options include every file in their data folder automatically: add a file, run `devbox run generate` (the pre-commit hook does it too), and it appears in the book.
    *   `books/lib/`: the template and components every book shares.
    *   `books/site.typ`: the web site, built from the same chapters and data.
*   `scripts/`: build and comparison scripts, run through Devbox (see below).
*   `docs/`: design documents, among them the product architecture (`docs/product/`): every feature of the books, by FQN.
*   `.github/workflows/`: CI and releases.

Each of these folders has a short `README.md` saying what is in it.

To add a book, create `books/<name>/` with a `book.yaml`, a `main.typ` and its `chapters/` (copy an existing book's `book.yaml` and `main.typ`, and change the name in `main.typ`). The build, the web site and CI pick it up automatically.

### Data files

Tables and classes live in YAML files under each book's `data/`, one file per entry. Descriptions, notes and other prose are [Markdown](https://commonmark.org/help/): `**bold**`, `*italic*`, a blank line between paragraphs, and `\` at the end of a line for a line break. Escape a line that starts with `+ `, `- ` or `* ` (`\+ 1 NAC`) so it doesn't turn into a list.

Each file's first line names its schema (`books/lib/schemas/`). Editors with the YAML language server (e.g. VS Code's YAML extension) use it to autocomplete fields and flag mistakes, and the pre-commit hook and CI reject a file that doesn't match. Copy that line when you add a file.

## Building

The toolchain is managed with [Devbox](https://www.jetify.com/devbox). It pins the Typst version and the fonts the books use, so everyone gets the same PDF as CI. It works on Linux, macOS and Windows (inside WSL2). You don't need to know Nix: the Devbox installer sets it up for you.

1. [Install Devbox](https://www.jetify.com/docs/devbox/installing_devbox/).
2. From the repository root:

```sh
devbox run build            # build every book into build/<book>.pdf
devbox run build evolution-classes  # build one book
devbox run watch evolution-classes  # rebuild a book whenever a file changes
devbox run site             # build the web site into build/site/
devbox run site --serve     # build the web site and open it at http://localhost:1414
devbox run site --watch     # rebuild the web pages whenever a file changes (http://localhost:3000)
devbox run check            # run the formatting/validation hooks and build everything (warnings fail)
devbox run compare          # show which rendered pages differ from origin/main (or: compare <ref>)
devbox run generate         # after adding, removing or renaming a data file: update the generated file lists
```

`devbox shell` gives you a shell with `typst` and `pre-commit` on the `PATH`. It also installs the git pre-commit hook the first time. If you use [direnv](https://direnv.net/), run `direnv allow` once and the environment loads automatically when you `cd` into the repo.

### Web site

The same sources also build a web site: every book as HTML pages, one per chapter, with a sidebar listing the books, full-text search ([Pagefind](https://pagefind.app)) and a link to each book's PDF. It is published at <https://christiffer.github.io/labyrinthe_books/>, updated with every release. The PDF stays the printable edition. The site only has to be readable, so it doesn't copy the PDF's layout.

It uses Typst's experimental HTML export, so the build allows the "export is experimental" warning. Any other warning, such as "was ignored during HTML export", means a page lost content, and `devbox run check` fails on it. Search only works when the site is served (`--serve`), not when you open the files directly. In `--watch` mode, search and the PDF links don't work.

The cover shows `git describe` as the edition and the current month as the date. To override them, set `VERSION` and `DATE`, e.g. `VERSION=1.0.0 DATE="Jan 2027" devbox run build`.

## Releasing

Versions are calendar-based: `YY.MM.N`, where `N` counts the releases in that month (`26.12.1`, `26.12.2`, `27.01.1`, …). The cover shows the version and the month, e.g. "Edition: 26.12.1 / Dec 2026".

To release whatever is on `main`, run the **Release** workflow (GitHub → Actions → Release → Run workflow), or:

```sh
gh workflow run release.yml
```

That makes a pre-release, for review: `YY.MM.N-rc1`, then `-rc2`, … Its changes PDFs highlight every change since the last full release, not only since the last pre-release. Once all of those changes are signed off, release them in full, as `YY.MM.N`: untick **prerelease**, or add `-f prerelease=false`.

The first full release to compare with is the original edition: every book as first transcribed, on a commit of its own that `scripts/original.sh` makes.

The workflow picks the next version for the current month, tags the commit, builds every book and publishes a GitHub release with the PDFs (`<book>-<version>.pdf`) and the web site (`site-<version>.zip`) attached. The same site goes live on [GitHub Pages](https://christiffer.github.io/labyrinthe_books/), replacing the previous release's (a pre-release changes neither the site nor Rules in chat). To read an older release's site, unzip it and serve the folder, e.g. `python3 -m http.server -d site`. `scripts/next-version.sh` prints the version the next full release would get (`--pre`: the next pre-release).

The release notes list the pull requests merged since the last full release under each book they change, with a link to that book's changes PDF, and under Framework for everything else. They come from the labels the **Label** workflow puts on every pull request (`book: <book>` for each book it touches, `framework` for anything else): fix a wrong label on the pull request before releasing. `scripts/release-notes.sh <tag>` prints the notes for a release.

You can also push a tag by hand (`git tag v26.12.3 && git push origin v26.12.3`). It must be `vYY.MM.N`. A suffix such as `-rc1` publishes it as a pre-release. Every pull request also builds the books: the PDFs and the web site are downloadable artifacts of the "Check" run, and a comment on the PR (updated on every push) lists any pages that render differently from the base branch, with links to the PDF of each changed book and to the same book with its rules changes highlighted.

## Contributing

- **Found a typo, a wrong value or an unclear rule?** Open an issue saying which book, page and entry. Rules changes need the Labyrinthe Club's agreement, so an issue is the place to raise them.
- **Improving the build, the layout or the web site?** Pull requests are welcome. Run `devbox run check` before you push: CI runs the same check, and a comment on the pull request shows any pages that render differently.

## Copyright and licences

The rules, text and artwork are © The Labyrinthe Club Ltd., all rights reserved. The code that builds them (scripts, Typst template and components, schemas, web site) is licensed under the [GNU GPL v3 or later](LICENSE). [COPYRIGHT.md](COPYRIGHT.md) says which files are which.
