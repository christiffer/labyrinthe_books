---
component: suggestion_checks
title: Suggestion checks
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions::before_sending
  - labyrinthe::books::suggestions::what_can_be_changed
---

# Suggestion checks

The checks run on a draft before it can be sent (product `before_sending`), in the [chat server](contributing.md)'s contribute mode, in Python, against the edition's [sources](source_map.md). They are the parts of the committee's checks that can run in well under a second without Typst. The full build runs anyway on the pull request the committee opens ([Take-up](take_up.md)).

## Errors (the draft can't be sent)
| Check | Same as |
| --- | --- |
| Only editable parts change: the prose and value fields of a data file the source map lists (not column headings or fixed labels), text of a Markdown file; a value keeps its type (a number stays a number); nothing is added, removed or moved, and only a heading inside Markdown is renamed (product `what_can_be_changed` 1-3) | — |
| Only words, bold and italics: no new links, headings, lists, tables, images, HTML or include lines (`what_can_be_changed` 1). Links and include lines already there must stay as they are. Every link counts: one nested in another link's words, a reference link (`[words][label]`) and a link reference definition (`[label]: address`) too | — |
| Markdown traps: a new line that starts with `+ `, `- `, `* `, `#` or `1. ` and would become a list or heading is refused, with the escaped form offered; so is one that would become a table (a `|` first, or a delimiter row such as `--|--`) or a block of code (a fence, or four spaces or a tab after a blank line) | CLAUDE.md, Data files |
| The changed data file still validates against its schema, and reads back as the original with only the changed fields different | `check-schemas.sh` |
| References (`](#slug)`, `](#book:slug)`) still resolve against the edition's targets | the site's reference check |
| Length: a part grows by at most 5,000 characters | — |

## Warnings (sent with the request)
| Check | Product |
| --- | --- |
| A word removed or changed is a term in `GLOSSARY.md`: the warning quotes its entry | `before_sending` 2 |
| A renamed heading is the target of references: the warning lists them, from the index's `refs_in` | `before_sending` 3 |
| The source is printed by several books: the warning names them | `before_sending` 4 |

The checks take linear time in the draft's length (contributor text may be long, and a regex holds the server's interpreter while it runs): their patterns have no nested unbounded runs, and a part that grows by too much is refused before any of them reads it.

Each message is plain English, names the part by its label (never a file or a field's path), and says how to fix it ("Line 3 starts with "+ 1 NAC", which the books would show as a list. Write it as "\+ 1 NAC"."). The same function serves the MCP tool and the suggest page, and its messages are tested one by one against small made-up sources in `chat/tests/fixtures/`.
