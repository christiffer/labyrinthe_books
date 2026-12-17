---
fqn: labyrinthe::books::suggestions::on_the_site
title: Suggesting on the site
status: planned
milestone: suggestions
planned_changes: [one_site]
uses:
  - labyrinthe::books::site
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::suggestions::what_can_be_changed
  - labyrinthe::books::suggestions::before_sending
  - labyrinthe::books::suggestions::reporting_problems
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suggesting on the site

`labyrinthe::books::suggestions::on_the_site`

| | |
| --- | --- |
| Status | Planned · Suggestions · changes planned in One site |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

Each entry and text section on the site has a "Suggest an edit" link. It opens the passage in a simple editor beside a preview of how it will look, or, for a passage that can only be reported, a form to report a problem with it.

## User stories

- As a contributor reading the site, I want to fix a typo where I see it, so that it takes a minute.

## Business rules

1. The editor offers only what a suggestion can change: words, bold and italics.
2. The preview shows the new wording with its paragraphs, bold and italics, close to how the site prints it. Pointers to other passages and text shared from another passage are marked in it rather than live.
3. Where a passage can't be edited, the link offers a report instead.
4. A passage opened from an older release of the site opens as the current release prints it, and says so, asking the contributor to check it is the passage they meant.
5. *Planned in One site:* A passage opened from an earlier edition that is still online is matched in the latest release by that edition, and only a passage the latest release no longer has asks the contributor to check.
6. *Planned in One site:* The editor and its preview look like the site: the same lettering, colours and layout.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](filing.md): Filing for the committee (planned: Suggestions)
- [`labyrinthe::books::suggestions::what_can_be_changed`](what_can_be_changed.md): What can be changed (planned: Suggestions)
- [`labyrinthe::books::suggestions::before_sending`](before_sending.md): Checks before sending (planned: Suggestions)
- [`labyrinthe::books::suggestions::reporting_problems`](reporting_problems.md): Reporting a problem (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::signed_in`](../site/signed_in.md): Signed in across the site (planned: One site)
