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
- The **hidden block** carries what [Take-up](take_up.md) needs: the source, field, the wording before and after, and the commit of the edition it was read in (product `filing` 4, 6). A report has no `changes`.
- **Credit** is the name chosen at the time of filing (product `credit` 1). An email address never appears (product `privacy` 1). The issue's author is the GitHub App's bot account.
- The format is defined once, in a Python module the chat server and Take-up share (`chat/src/labyrinthe_chat/requests.py`), with tests both ways (write, then parse).

## Filed by hand
An issue form (`.github/ISSUE_TEMPLATE/suggestion.yml`, `problem.yml`) asks for the same things for anyone using GitHub directly, and applies the kind label. It has no hidden block, so Take-up treats it as a request to reword by hand. `label.yml` gains an issue job that adds `book:` labels from a "Book" dropdown.
