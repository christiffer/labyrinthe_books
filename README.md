# Labyrinthe Rulebooks

This repository contains the source files for a series of rulebooks for the Labyrinthe live role-playing game. The rulebooks are written in [Typst](https://typst.app/), a modern typesetting system.

The first book being worked on is the "Evolution (Classes)" rulebook, with sources located in the `typst/classes` directory.

## Repository Structure

*   `typst/`: This directory contains the source files for the new version of the rulebooks, organised into subdirectories for each book.
    *   `typst/classes/`: Contains the source for the "Evolution (Classes)" rulebook.
*   `old_srcs/`: This directory contains the source files for the old version of the rulebooks, which are being converted from.

## Building

The toolchain is managed with [Devbox](https://www.jetify.com/devbox). It pins the Typst version and the fonts the books use, so everyone gets the same PDF as CI. It works on Linux, macOS and Windows (inside WSL2). You don't need to know Nix: the Devbox installer sets it up for you.

1. [Install Devbox](https://www.jetify.com/docs/devbox/installing_devbox/).
2. From the repository root:

```sh
devbox run build            # build every book into build/<book>.pdf
devbox run build classes    # build one book
devbox run watch classes    # rebuild a book whenever a file changes
devbox run check            # run the formatting/validation hooks and build everything (warnings fail)
devbox run compare          # show which rendered pages differ from origin/main (or: compare <ref>)
```

`devbox shell` gives you a shell with `typst` and `pre-commit` on the `PATH`. It also installs the git pre-commit hook the first time. If you use [direnv](https://direnv.net/), run `direnv allow` once and the environment loads automatically when you `cd` into the repo.

The cover shows `git describe` as the edition and the current month as the date. To override them, set `VERSION` and `DATE`, e.g. `VERSION=1.0.0 DATE="Jan 2027" devbox run build`.

## Releasing

Push a version tag. CI builds every book and publishes a GitHub release with the PDFs attached. The cover shows the tag (minus the leading `v`) and the month of the tagged commit.

```sh
git tag v1.2.0
git push origin v1.2.0
```

A tag containing `-` (e.g. `v1.2.0-rc1`) is published as a pre-release. Every pull request also builds the books: the PDFs are a downloadable artifact of the "Check" run, and the job summary lists any pages that render differently from the base branch.

## Contributing

Contributions are welcome! If you would like to contribute to the rulebooks, please open an issue or submit a pull request.
