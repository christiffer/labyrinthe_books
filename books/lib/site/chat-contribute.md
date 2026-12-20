## Suggest changes from your chat

To suggest a change to a book's wording, or report a problem, from your assistant, connect this second address instead of the one above:

`{{CONTRIBUTE_URL}}`

It offers everything the first one does, so you need only this one. Unlike the first, it needs you to sign in: the first time, you sign in with Google, choose the name your suggestions are credited by and agree the contribution terms; then you approve the assistant on a page of ours that names the address it will send you back to.

### Signing in from Claude

1. Add it as a custom connector as above, but leave its sign-in to the server: don't choose **No sign-in**.
2. Choose **Connect**. Claude opens our sign-in page itself: sign in, then approve the connection.

In Claude Code, run `claude mcp add --transport http labyrinthe-contribute {{CONTRIBUTE_URL}}`, then type `/mcp` and choose it to sign in.

### Signing in from ChatGPT

On the plans that can add custom MCP servers (see above):

1. Add it as a custom MCP server as above, but choose the sign-in option under authentication instead of none.
2. ChatGPT opens our sign-in page: sign in, then approve the connection.

### Signing in from another assistant

Add a remote server with this address, using "Streamable HTTP", and let it sign you in. It opens our sign-in page in your browser.

### Sending a suggestion or report

Ask the assistant to fix the passage you have in mind. It shows you exactly what would change, and nothing is sent until you agree. Claude and ChatGPT ask you in the chat itself where they can; other apps, Claude Code among them, give you a link to a page of ours where you check it and confirm. Each suggestion or report is published at once on the rules committee's public list, credited to your chosen name, never your email address. You can send 20 a day (3 in your account's first week).
