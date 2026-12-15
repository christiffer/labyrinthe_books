---
component: suggest_page
title: Suggest page
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions::on_the_site
  - labyrinthe::books::site
---

# Suggest page

"Suggest an edit" on the site, and the editor it opens.

## The link on the site
- `books/lib/refs.typ` puts a small "Suggest an edit" link in every target's anchor (each entry and heading; one per heading, on its own label when it has one), to `<SUGGEST_URL>?ref=<book>:<id>&edition=<version>`, its accessible name "Suggest an edit to <title>". `<id>` is the anchor's id: the slug, or `<slug>~n` for a repeated title, which the index resolves as an alias. Because `~n` counts the targets before it, the page compares `edition` with the server's and, when they differ, shows the entry's title and asks the contributor to confirm it is the passage they meant. The site doesn't need to know which targets are editable: the page says so.
- Like the connect page's `CHAT_URL`, the repository variable `SUGGEST_URL` switches it on, for full releases only (`--input suggest-url=…`). Without it, no link is rendered. `devbox run check` builds with a test address, so the links can't break unnoticed.
- The link is hidden from Pagefind (`data-pagefind-ignore`) and from the rules index's text.

## The page
Served by the chat server's contribute mode (`/contribute/suggest`), not the static site, so its session cookie is first-party ([Contributing](contributing.md#sign-in)).
- Signed out: a "Sign in with Google" button, then back here. A new account chooses its name and agrees the terms first.
- It shows the entry's title, book and edition, and one box per editable part ([Source map](source_map.md)), each with the part's label ("Description", "Level 3").
- **The editor** is a plain text box with Bold and Italic buttons, which write `**` and `*` (product `on_the_site` 1). Contributors see the Markdown, kept to those two marks; nothing else is offered.
- **The preview** beside it renders the part with the site's own stylesheet (`theme.css`, `site.css`) and the same Markdown rules as the books (no smart quotes, no raw HTML), so it reads as the site prints it (product `on_the_site` 2). The PDF's layout isn't previewed.
- **Checks** run as the contributor pauses typing, through the same function as the MCP tool ([Suggestion checks](suggestion_checks.md)); errors and warnings show under the box.
- "Send" files the request and shows its link. A layout passage, or a contributor who'd rather describe it, gets "Report a problem" instead: a text box.
- A small page: server-rendered HTML with one script, no framework, and no third-party requests.
