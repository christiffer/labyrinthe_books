---
component: requests
title: Requests (issues)
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::suggestions::reporting_problems
  - labyrinthe::books::suggestions::accounts::credit
---

# Requests (issues)

A suggestion or a problem report is filed as a **GitHub issue**, never a pull request (product `suggestions::filing` 1). Only the committee opens pull requests, with [Take-up](take_up.md).

## Labels
- `suggestion` (a suggested change) or `problem report` (product `filing` 2). Both are new labels.
- `book: <book>` for every book the request is about: the target's book and every book that prints the same source ([Source map](source_map.md)). These are the labels `label.yml` already gives pull requests, so issues and pull requests for a book list together.
- Nothing else. The committee adds its own labels (`question`, `wontfix`…) as for any issue.

## Body
Written by the [chat server](contributing.md#filing) when it files, and readable without any tool:

~~~markdown
**Suggested by** Ana Ferreira · **Passage** [Teleport](https://…/wizards-grimoire/spells.html#teleport) in *The Wizards Grimoire* · **Edition** v26.12.1 · **From** chat

### Wording
```diff
- The caster may teleport up to 10 yards.
+ The caster may teleport up to 10 metres.
```

### Checks
- ⚠ "yards" is listed in the glossary as correct.

### Why
(the contributor's note, if any)

<!-- labyrinthe-request
{"version": 1, "kind": "suggestion", "ref": "wizards-grimoire:teleport", "edition": "v26.12.1", "commit": "…",
 "changes": [{"file": "books/wizards-grimoire/data/spells/teleport.yaml", "field": "description", "before": "…", "after": "…"}],
 "credit": "Ana Ferreira"}
-->
~~~

- The **title** is `Suggestion: <entry title> (<book title>)` or `Problem: <entry title> (<book title>)`.
- The **hidden block** is the body's last thing, and holds the whole request as JSON on one line: `version`, `kind`, `ref`, `entry_title`, `book_title`, `url`, `edition`, `commit`, `source`, `credit`, `note`, `warnings`, `changes` (each `file`, `field`, `before`, `after`), `books`, `also` (a report's other passages, each `ref`, `entry_title`, `book_title`, `url`: two books that disagree, product `reporting_problems` 1; shown after the passage as **Also**, and their books labelled too) and `draft_key` (the draft's random key, so the chat server can find the issue it filed when a timeout left that unclear, and never file a draft twice). A change's `field` is a data file's field (keys joined by `.`, which may hold single spaces, list items `[n]`: `stats.Available To`, `levels[2].description`), or for a Markdown file the section's key as the [source map](source_map.md) names it (`key`, `key~n` for a repeated heading, `""` for the text before the first heading); a renamed heading also carries `heading_before` and `heading_after` (both or neither; a Markdown section's `before`/`after` are then its body, a data field's already hold the renamed heading), and the readable diff shows it as a `Heading:` line. That's what [Take-up](take_up.md) needs: the source, field, the wording before and after, and the commit of the edition it was read in (product `filing` 4, 6). It is never cut, so the note is kept whole there when the readable part is cut; a note is 20,000 characters at most. A report has no `changes`. `ref` is a target of the rules index: `<book>:<slug>`, `<book>:<slug>~n` for a repeated title, or an entry's own id.
- **Untrusted text:** the contributor's note is quoted (so nothing in it can pass for the body's own sections, nor an open code fence reveal the block), and it and the credited name show as plain text (product `filing` 7): Markdown's characters are escaped (and a line's list, rule or heading-underline marker), indentation is kept as no-break spaces (never a code block), there is no raw HTML, and a zero-width space breaks every mention (`@`), issue reference (`#12`, `owner/repo#12`, `GH-12`) and bare link (`https://`, `www.`), so nothing links outside the issue or notifies anyone; text with a carriage return, a control character or a bidirectional override is refused, so the readable diff is what the data holds. Anyone can write a block into an issue by hand: a request is trusted only from an issue the GitHub App's bot opened.
- **Credit** is the name chosen at the time of filing (product `credit` 1), and every request has one. An email address never appears (product `privacy` 1). The issue's author is the GitHub App's bot account.
- The format is defined once, in a Python module the chat server and Take-up share (`chat/src/labyrinthe_chat/requests.py`), with tests both ways (write, then parse).

## Only through Suggestions
There are no issue forms for filing a suggestion on GitHub directly: every request comes through the chat server, from an account that has agreed the terms and passed the checks and limits. The committee can still open an ordinary issue; Take-up ignores any issue the bot didn't open.
