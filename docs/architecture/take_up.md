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

Everything in the event is untrusted (anyone can file an issue or comment):
- The job runs only for `issue_comment` on an issue, never a pull request (`github.event.issue.pull_request` unset), and its `concurrency` group is the issue, so two `/take-up`s on one issue can't race.
- Event fields (the comment, the issue's title and body) reach scripts only through `env:`, never `${{ … }}` inside `run:`. `scripts/take-up.py` parses the comment with a strict pattern: `/take-up` alone, or `/take-up into: #<number>`.
- The App token is minted in a later step, only after the permission check passed.
- Each change's `file` must be a data or text file of a book that the source map names; anything else (a `.typ` file, `books/lib/`, a workflow) refuses the whole request.
1. It reads the hidden block, but only from an issue the Labyrinthe suggestions bot authored and no one else has edited: a block in anyone else's issue is ignored, since anyone can write one.
2. `scripts/take-up.py` applies each change to `main`, field by field: when the field on main is still the `before` wording, it becomes `after`. When main has changed since the edition, it merges the two (three-way, word by word, base `before`). If they overlap, it keeps main's wording, adds the suggestion as a comment on the pull request, and marks the pull request "needs reconciling" (product `filing` 6).
3. `devbox run generate` and the formatters run, as the pre-commit hooks would.
4. It opens a **draft pull request** on a branch `suggestion/<issue>`, titled from the issue, whose body says `Closes #<issue>` and "Suggested by <name>". The usual `label.yml` and `check.yml` run on it, with the preview and changes PDFs.
5. It answers on the issue with the pull request's link, where the contributor follows it (product `filing` 5).

The committee then edits the branch like any other: rewords, adds other requests' changes (`/take-up` on another issue with `into: #<pr>` adds to an open pull request: combining), or closes the issue with a reason (declining).

On any other issue (not opened by the bot, or without a block), `/take-up` answers that it only takes up requests sent through Suggestions.

## Opening the pull request
A pull request opened with the workflow's `GITHUB_TOKEN` doesn't trigger other workflows, so `check.yml` wouldn't run. The workflow opens it with a token of a second GitHub App, **Labyrinthe take-up** (`actions/create-github-app-token`), with Contents, Pull requests and Issues write, and no Workflows permission. Its key is a secret of a GitHub environment that only `main` can use, so a workflow on another branch can't read it, and it is never in the homelab: the filing App in the contribute pod can't push code. Branch protection on `main` applies to the App too, so it can only open pull requests.

## Credit in the release notes
`scripts/release-notes.sh` already lists each merged pull request. For one that closed a request, it adds "suggested by <name>" for a suggestion, or "reported by <name>" for a problem report, from the request's hidden block (product `release_notes` 2), and a pull request combining several credits each name ("suggested by Ana and Ben, reported by Cy"). As in Take-up, the block counts only in an issue the Labyrinthe suggestions bot opened, and the name is escaped.

A credited name, in the release notes and in a take-up pull request's body, is shown as written but can't link, mention or reference anything (`credit_name` in `take_up.py`): its Markdown and HTML are escaped, `@` is followed by a zero-width space, and so are the `:` of a URL's `://`, the `www` of `www.`, the `#` of `#12` and the `GH` of `GH-12`; a run of 7 or more hex digits (a commit's hash) is broken after its first. The name is checked when it is chosen too (#579); this is the second line.

## As built (#565)
Where the build departs from or settles the design above:
- The script is `scripts/take_up.py` (not `take-up.py`), so that the tests (`chat/tests/test_take_up.py`) can import it. It runs in the chat project's environment (`devbox run --config chat take-up`) because it writes data files with the suggestion checks' YAML writer (`checks.py`), so a value keeps its style; its `credit` command needs only the standard library, for the release notes.
- The source map is that of the edition the request was read in: `sources.json` from that release's rules index. A release without one refuses the request, as a file it doesn't name does.
- A field main no longer has, a file that is gone, or a value that can't be written (a number that wouldn't be one) is treated as an overlap: main stays as it is, and the change is listed for reconciling. A request none of whose changes apply still gets a draft pull request (with an empty commit), for the committee to reconcile by hand.
- `into: #<pr>` adds only to an open pull request from a branch of this repository; the pull request's body gains the request's `Closes #<issue>` and credit.
- **Only main's code runs with the App's token.** The pull request's branch (with `into:`) is anyone's who can push a branch, so the take-up job never runs anything from it: devbox (main's `devbox.json`, no cache saved or restored), `take_up.py`, `generate.sh` and the formatters all come from main's checkout. The branch (or main, for a new pull request) is fetched into a directory of its own, a fresh repository with no hooks (`core.hooksPath=/dev/null`, `--no-verify`), as data. `take_up.py apply --root` writes into it; main's `generate.sh` runs on its books through a copy whose root is a link to them; the formatters are main's `yamlfmt` with main's `.yamlfmt.yaml`, and `take_up.py tidy` for what the trailing-whitespace and end-of-file hooks fix (the pre-commit hooks themselves aren't run, as their local entries are paths in the checkout they run in; `check.yml` runs them all on the pull request). The checkouts don't keep credentials; the fetch and the push are each given their token for that one git command (`GIT_CONFIG_*` in its environment), never in a git config, and the App's token is in no process's environment but `gh`'s. The token is minted with only contents, pull requests and issues write.
- **The request is checked once.** The `check` job reads the issue, refuses it unless the bot opened it and no one else has edited its text (GraphQL `lastEditedAt`, `editor` and `userContentEdits`: every editor must be the bot; with more edits than it can see, it refuses), and passes the request it validated to the `take-up` job as an artifact. The `take-up` job never reads the issue again, so an edit in between changes nothing. Anyone with write access, or another App with issues write, could edit the hidden block so that it no longer matches the diff the committee read: such an issue is answered that its text was edited, and the committee makes the change by hand.
- **Concurrency.** The `take-up` job's group is the issue. GitHub keeps only one pending run per group and cancels an older pending one, even with `cancel-in-progress: false`, so a single group for every `into:` (or one per pull request) would drop the middle one of three take-ups aimed at one pull request, silently. Instead, `into:` runs on different issues run side by side, and each retries when its push isn't a fast forward: it fetches the branch again and applies its request on top, up to five times. The pull request's body is read, appended to and read again until it has the request's `Closes #<issue>:` line, so two runs editing it at once both land. A run cancelled while it waits (a third `/take-up` on the same issue) answers on the issue that it was cancelled, from a job of its own.
- A problem report has no wording to take up: `/take-up` answers so, as for an issue the bot didn't open. The committee writes the change itself, and a pull request closing the report credits its contributor in the release notes as "reported by".
- The bot's login is the repository variable `SUGGESTIONS_BOT` (default `labyrinthe-suggestions[bot]`). It is checked in the forms the REST API (`<slug>[bot]`, type `Bot`) and `gh` (`app/<slug>`, a bot) give, which no person's login can take.
- A Markdown section's change names the section in `field` as the source map does: its key, `~n` after it for a repeated heading, empty for the text before the first heading. The request format (`requests.py`) doesn't yet accept the last two.
