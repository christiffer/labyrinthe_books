## Suggest changes from your chat

To suggest a change to a book's wording, or report a problem, from your assistant, connect this second address instead of the one above:

`{{CONTRIBUTE_URL}}`

It offers everything the first one does, so you need only this one. Connecting it signs you in with Google, the first time to choose the name your suggestions are credited by and agree the contribution terms; then you approve the assistant on a page of ours that names it.

- In Claude, add it as a custom connector as above, but leave the sign-in to the server: Claude opens the sign-in page itself. In Claude Code: `claude mcp add --transport http labyrinthe-contribute {{CONTRIBUTE_URL}}`.
- Other assistants: add a remote MCP server with this address, using "Streamable HTTP" and OAuth sign-in.

Ask the assistant to fix the passage you have in mind. It shows you exactly what would change, and nothing is sent until you agree: the server asks you itself, in the chat where your assistant can, or with a link to a page where you confirm it. Each suggestion or report goes to the rules committee as a public request, credited to your chosen name, never your email address. You can send 20 a day (3 in your account's first week).
