# Labyrinthe Rulebooks

This repository contains the source files for a series of rulebooks for the Labyrinthe live role-playing game. The rulebooks are written in [Typst](https://typst.app/), a modern typesetting system.

## Repository Structure

*   `books/`: one folder per rulebook.
    *   `books/evolution-classes/`: "Evolution (Classes)".
    *   `books/evolution-races/`: "Evolution (Races)".
    *   Each book has a `main.typ` (title, cover and chapter order), `chapters/` (the text) and `data/` (tables and class data). Chapters such as the multiclass options include every file in their data folder automatically: add a file, run `devbox run generate` (the pre-commit hook does it too), and it appears in the book.
    *   `books/lib/`: the template and components every book shares.
*   `scripts/`: build and comparison scripts, run through Devbox (see below).

To add a book, create `books/<name>/main.typ` that uses the shared `book()` template (copy an existing book's `main.typ`). The build and CI pick it up automatically.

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
devbox run check            # run the formatting/validation hooks and build everything (warnings fail)
devbox run compare          # show which rendered pages differ from origin/main (or: compare <ref>)
devbox run generate         # after adding, removing or renaming a data file: update the generated file lists
```

`devbox shell` gives you a shell with `typst` and `pre-commit` on the `PATH`. It also installs the git pre-commit hook the first time. If you use [direnv](https://direnv.net/), run `direnv allow` once and the environment loads automatically when you `cd` into the repo.

The cover shows `git describe` as the edition and the current month as the date. To override them, set `VERSION` and `DATE`, e.g. `VERSION=1.0.0 DATE="Jan 2027" devbox run build`.

## Releasing

Versions are calendar-based: `YY.MM.N`, where `N` counts the releases in that month (`26.12.1`, `26.12.2`, `27.01.1`, …). The cover shows the version and the month, e.g. "Edition: 26.12.1 / Dec 2026".

To release whatever is on `main`, run the **Release** workflow (GitHub → Actions → Release → Run workflow), or:

```sh
gh workflow run release.yml
```

It picks the next version for the current month, tags the commit, builds every book and publishes a GitHub release with the PDFs attached (`<book>-<version>.pdf`). `scripts/next-version.sh` prints the version the next release would get.

You can also push a tag by hand (`git tag v26.12.3 && git push origin v26.12.3`). It must be `vYY.MM.N`. A suffix such as `-rc1` publishes it as a pre-release. Every pull request also builds the books: the PDFs are a downloadable artifact of the "Check" run, and a comment on the PR (updated on every push) lists any pages that render differently from the base branch.

## Contributing

Contributions are welcome! If you would like to contribute to the rulebooks, please open an issue or submit a pull request.
