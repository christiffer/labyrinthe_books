# Workflows

- `check.yml`: on pull requests and pushes to `main`, runs `devbox run check` and uploads the web site. On pull requests it also compares the rendered pages with the base branch and uploads the changes PDFs. The `pdfs` job then uploads each changed book's PDF and changes PDF unzipped, as artifacts of their own, and the `comment` job posts the comparison on the PR with links to them.
- `release.yml`: tags the next `vYY.MM.N` version (or uses a pushed tag) and publishes a GitHub release with the PDFs, their changes PDFs and the zipped site. See "Releasing" in the root `README.md`.
