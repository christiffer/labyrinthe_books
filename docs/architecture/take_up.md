---
component: take_up
title: Take-up
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::suggestions::accounts::credit
  - labyrinthe::books::releases::release_notes
---

# Take-up

How the committee turns a [request](requests.md) into a pull request (product `filing` 5, 6).

## `/take-up`
A comment `/take-up` on a request, by someone with write access, starts `.github/workflows/take-up.yml` (`issue_comment`; the commenter's permission is checked through the API, not trusted from the comment).
1. It reads the hidden block, but only from an issue the Labyrinthe suggestions bot authored: a block in anyone else's issue is ignored, since anyone can write one.
2. `scripts/take-up.py` applies each change to `main`, field by field: when the field on main is still the `before` wording, it becomes `after`. When main has changed since the edition, it merges the two (three-way, word by word, base `before`). If they overlap, it keeps main's wording, adds the suggestion as a comment on the pull request, and marks the pull request "needs reconciling" (product `filing` 6).
3. `devbox run generate` and the formatters run, as the pre-commit hooks would.
4. It opens a **draft pull request** on a branch `suggestion/<issue>`, titled from the issue, whose body says `Closes #<issue>` and "Suggested by <name>". The usual `label.yml` and `check.yml` run on it, with the preview and changes PDFs.
5. It answers on the issue with the pull request's link, where the contributor follows it (product `filing` 5).

The committee then edits the branch like any other: rewords, adds other requests' changes (`/take-up` on another issue with `into: #<pr>` adds to an open pull request: combining), or closes the issue with a reason (declining).

A request filed by hand (no block) gets an empty draft pull request linked to it, to be written by hand.

## Opening the pull request
A pull request opened with the workflow's `GITHUB_TOKEN` doesn't trigger other workflows, so `check.yml` wouldn't run. The workflow opens it with a token of the same GitHub App (`actions/create-github-app-token`), which needs Contents and Pull requests write on the repository, besides Issues. Its key is a repository secret.

## Credit in the release notes
`scripts/release-notes.sh` already lists each merged pull request. For one that closed a request, it adds "suggested by <name>", from the request's hidden block (product `release_notes` 2), and a pull request combining several credits each name.
