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
- It gives the server's address (`--input chat-url=…`, from the deploy's configuration) with a copy button, then step-by-step instructions for Claude (custom connector), ChatGPT (connector / developer mode), and "any MCP client".
- It says what the assistant can and can't do: the assistant reads the rules and can't change them; it answers from the latest released edition, and changes since then arrive with the next release; no account is needed. It also tells players to check the linked rule.
- A link to it goes in the sidebar, under the books, and on the landing page.
- The page is left out of the build when there's no `chat-url`, so a fork or a local build doesn't advertise a server that isn't there.
