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
Served by the chat server's contribute mode (`/contribute/suggest`, `chat/src/labyrinthe_chat/contribute/suggest.py`), not the static site, so its session cookie is first-party ([Contributing](contributing.md#sign-in)).
- **Signed out:** it goes through Google sign-in (`/contribute/signin?next=…`) and back to the same passage. A new account, or one without a name or the current terms, chooses its name and agrees the terms on the account page first, which keeps the way back.
- **The passage:** its title, book and edition, and a link to it on the site. When the link's `edition` isn't the server's, a notice says so and asks the contributor to make sure it is the passage they meant (product `on_the_site` 4): an anchor's `~n` counts the targets before it, and the server keeps no earlier edition to compare with. The edition is named only when it looks like one (`vYY.MM.N`), otherwise "another edition", and a missing passage's name is cut to 80 characters, so that a crafted link can't put its own words on the page.
- **The boxes:** one per editable part ([Source map](source_map.md)), each with the part's label ("Description", "Level 3"). Prose (and any value of several lines) is a text box with **Bold** and **Italic** buttons, which write `**` and `*` around the selection (product `on_the_site` 1); a one-line value is a one-line box; a number a one-line box that says it is a whole number or a number (`inputmode`, `pattern`; the checks refuse anything else). A heading that can be renamed has a box of its own. A part with shared-text lines says to keep them, and a part several books print says which. Contributors see the Markdown, kept to bold and italics.
- **The preview** beside each box renders the part by the books' Markdown rules (`preview.py`: paragraphs, soft and hard breaks, bold and italics, escapes, no smart quotes, no raw HTML; links, runes, shared-text lines, headings and lists already there shown as they read), so it reads as the site prints it (product `on_the_site` 2). The PDF's layout isn't previewed.
- **Check** drafts the suggestion through the same code as the MCP tool `draft_suggestion` (`drafting.py`, [Suggestion checks](suggestion_checks.md)) and shows each changed part's diff (removed and added lines) with its preview, the errors ("It can't be sent until this is fixed") and what is pointed out, in the checks' plain words. If it can be sent, the agreement (the request is published at once, under the contributor's chosen name) and **Send** follow, for that draft: the page is the agreement, so there is no confirm step. Send files it through `Filer.file`, as the MCP tools and the confirm page do, and shows the request's link and a way back to the passage.
- **As you type** (the one script): the previews and checks follow after a pause (`POST /contribute/suggest/preview`, which keeps no draft), and a Send button under an older draft is removed. Without the script, Check does the same.
- **Report a problem** is offered for every passage, and alone for one set into a book's layout, one with no editable parts or one whose source can't be read (each said in its own words): a description and, optionally, other passages it is about (links from the site or refs, one a line, as `draft_report`'s `also`; the lines are counted before any is looked up). It is reviewed, then sent the same way.
- **States:** a suspended account sees the reason and no form; an account without a name or the current terms, contributing not open yet (draft terms), a limit reached (with the time it frees up) or filing not set up are said at the top, and Check then shows the same reason where Send would be. Nothing is filed until Send.
- **Load:** the checks and previews take a while on a long text (a third of a second on 170 KB), so each page that runs them is built in a worker thread (`anyio.to_thread`), never on the event loop, and at most `drafting.MAX_CHECKS` checks run at once, shared with the MCP tools; one that waits longer than `CHECK_WAIT` is told the server is busy (503). A part that grows by more than the checks allow is refused on its length before anything else reads it, and is neither diffed nor previewed. A Check that fails keeps no draft (there is nothing to send), and the drafts in memory are capped by size as well as count, per account and in all (`filing.Drafts`).
- A small page: server-rendered HTML with one script (`/contribute/suggest.js`, from this server) and its stylesheet (`/contribute/suggest.css`), no framework, and no third-party requests. Its CSP adds `script-src 'self'; connect-src 'self'` to the other pages' policy; a passage with no editor gets no script.

### Departures from the first design
- **The preview's stylesheet** is the contribute pages' own, in the theme's red and a serif face, not the site's `theme.css` and `site.css`: those live on the static site, another origin, so loading them would be a third-party request. Shipping them (and the fonts) with the rules index would let the preview match the site exactly.
- **Checks as you type** run through a JSON endpoint beside the Check button rather than replacing it, so that the page works without the script and Send is always under the draft it sends.
