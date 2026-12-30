---
fqn: labyrinthe::books::suggestions::filing
title: Filing for the committee
status: planned
milestone: suggestions
planned_changes: [draft_rules]
uses:
  - labyrinthe::books::suggestions::accounts::credit
  - labyrinthe::books::suggestions::before_sending
  - labyrinthe::books::content::shared_content
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Filing for the committee

`labyrinthe::books::suggestions::filing`

| | |
| --- | --- |
| Status | Planned · Suggestions · changes planned in Draft rules and review documents |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

A sent suggestion or report is filed as a request on the rules committee's public list of work, credited to the contributor and marked with the books it is about and whether it is a suggested change or a problem. It changes nothing by itself: the committee decides which requests to take up, and makes a proposal from each one it takes up, which is then previewed, checked and reviewed like any other. The contributor is given the request's link and can follow it in public.

## User stories

- As a contributor, I want a link to my suggestion, so that I can see what becomes of it.
- As a member of the rules committee, I want suggestions to arrive on the list of work I already sort, marked by book, so that I decide which are worth taking up before anyone drafts a change.
- As a member of the rules committee, I want a suggestion to carry the exact wording it proposes, so that taking it up doesn't mean typing it again.

## Business rules

1. Each suggestion or report is filed as one request, never as a proposal: only the rules committee makes proposals.
2. A request is marked with every book it is about, including each book that prints shared text it changes, and as either a suggested change or a problem report, so that it is listed with the rest of the work on those books.
3. A request is credited to the contributor's chosen name, and says which passage it is about and the release the contributor read it in.
4. A suggested change carries the passage's wording as the contributor read it and as they would have it, with the warnings the checks gave.
5. The rules committee may take a request up as it is, reword it, combine it with others, or decline it with a reason; the proposal made from it links back to it.
6. If the books have changed since the contributor read the passage, the committee reconciles the two when it takes the request up.
7. A request shows what the contributor wrote as plain text, never as formatting, links or mentions.
8. The rules committee can hide or remove a request that is spam or abuse, and deal with the open requests of an account it suspends.
9. A suggested change can be turned into a proposal for the committee to review in one step, alone or added to another proposal that is still open. A report, or a suggestion that can no longer be applied, the committee writes up by hand.
10. A request is published as soon as it is sent.
11. *Planned in Draft rules and review documents:* The rules committee can mark a request as under review, which puts it in the review documents; the mark shows on the request.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts::credit`](accounts/credit.md): Credit (planned: Suggestions)
- [`labyrinthe::books::suggestions::before_sending`](before_sending.md): Checks before sending (planned: Suggestions)
- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::documents`](../review/documents/README.md): Review documents (planned: Draft rules and review documents)
- [`labyrinthe::books::suggestions::in_chat`](in_chat.md): Suggesting in chat (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](on_the_site.md): Suggesting on the site (planned: Suggestions)
- [`labyrinthe::books::suggestions::reporting_problems`](reporting_problems.md): Reporting a problem (planned: Suggestions)
- [`labyrinthe::books::releases::release_notes`](../releases/release_notes.md): Release notes
