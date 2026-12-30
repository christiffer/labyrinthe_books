---
component: connect_page
title: Connect page
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat::connecting
  - labyrinthe::books::site
---

# Connect page

A page of the web site, `chat.html`, that says how to connect an assistant to the books (product `site` 3, `chat::connecting` 3).

- It is rendered by `books/site.typ` like every other page, from Markdown in `books/lib/site/chat.md`. It is about the site, not a book's content, so it isn't in a book's folder.
- It gives the server's address with a copy button: the repository variable `CHAT_URL`, which `release.yml` passes to the site build (`--input chat-url=…`) for full releases only, so a pre-release's site has no page. The same variable switches on the probe and the monthly report ([Monitoring](monitoring.md#switched-on-by-chat_url)). Then step-by-step instructions for Claude (custom connector), ChatGPT (connector / developer mode), and "any MCP client".
- It says what the assistant can and can't do: the assistant reads the rules and can't change them; it answers from the latest released edition, and changes since then arrive with the next release; no account is needed. It also tells players to check the linked rule.
- A link to it goes in the sidebar, under the books, and on the landing page.
- The page is left out of the build when there's no `chat-url`, so a fork or a local build doesn't advertise a server that isn't there. `devbox run check` builds it with a test address (`scripts/site.sh --chat-check`), so it can't break unnoticed.
- The steps say when they were last checked against the vendors' help pages. The monthly report reminds us to check them again (product `chat::connecting` 4).

## Suggestions
*Planned in Suggestions.* With `suggest-url` set too (contributing switched on), the page gains a section (`books/lib/site/chat-contribute.md`, #563) on the second address, `/contribute/mcp`, for contributors: connecting it signs them in with Google, and it offers the reading tools too, so a contributor needs only that one (product `chat::connecting` 5; [Contributing](contributing.md)). Its address is the suggest page's with `/contribute/mcp` for `/contribute/suggest`, and `--chat-check` checks it is there.
