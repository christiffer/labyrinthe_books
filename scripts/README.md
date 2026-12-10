# Scripts

The build and maintenance scripts. Run them through Devbox (`devbox run <command>`, see `devbox.json`), which provides the pinned tools and fonts. Each script's header explains its options.

- `build.sh`: builds the books into `build/<book>.pdf` (`devbox run build`, `watch`).
- `site.sh`: builds the web site into `build/site/` (`devbox run site`).
- `env.sh`: settings `build.sh` and `site.sh` share (edition, date, font path, book list).
- `generate.sh`: writes each book's `data/_files.yaml` (`devbox run generate`).
- `check-schemas.sh`: validates data files against their schemas (pre-commit and CI).
- `compare.sh`: compares rendered pages with another git ref (`devbox run compare`).
- `changes.sh` and `changes.py`: build PDFs with the rules changes since a release highlighted (`devbox run changes`).
- `next-version.sh`: prints the next release tag (used by the release workflow).
- `tool.sh`: runs a devbox-pinned tool from the git hooks.
