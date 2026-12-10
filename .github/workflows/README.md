# Workflows

- `check.yml`: on pull requests and pushes to `main`, runs `devbox run check` and uploads the web site. On pull requests it also compares the rendered pages with the base branch (posted as a PR comment) and uploads the changes PDFs.
- `label.yml`: labels each pull request with the books it changes (`book: <book>`) and `framework` for anything else (`scripts/pr-labels.sh`). The release notes group pull requests by these labels.
- `release.yml`: tags the next `vYY.MM.N` version (or uses a pushed tag) and publishes a GitHub release with the PDFs, their changes PDFs and the zipped site. The notes come from `scripts/release-notes.sh`. See "Releasing" in the root `README.md`.
