Ask your chat assistant about the rules, and it looks them up in these books: it quotes the rule it relies on and links you to it here, so you can check it.

## Connect your assistant

You need an assistant that can connect to outside services (connectors, or "MCP servers"). Add one with the address above. The server needs no account or sign-in of its own, but your assistant's own account and plan terms apply.

### Claude

On the web (claude.ai) and in the Claude Desktop app, which share their connectors:

1. Open **Customize**, then **Connectors**.
2. Choose **+ Add**, then **Add custom connector**.
3. Paste the address above and choose **Continue**. Name it "Labyrinthe rules", choose **No sign-in**, and choose **Add**.
4. In a conversation, choose the **+** button, then **Connectors**, turn on "Labyrinthe rules", and ask away.

A free account can add one custom connector. On a Team or Enterprise plan, only an owner can add one, under **Organization settings**, then **Connectors**; members then find it under **Customize**, then **Connectors**, and choose **Connect**.

In Claude Code, run:

```
claude mcp add --transport http labyrinthe-rules {{CHAT_URL}}
```

### ChatGPT

OpenAI documents custom MCP servers for ChatGPT Business, Enterprise and Edu, on the web only. On those plans, if your workspace lets you create plugins:

1. Open **Plugins**, choose the **+** button, then **Add custom MCP server**.
2. Name it "Labyrinthe rules", paste the address above under **Connection**, with no authentication, and create it as a plugin.
3. In a conversation, type **@** and choose it.

On Plus and Pro it is less clear: OpenAI's pages have said different things over time about whether these plans can add their own MCP servers (through **Developer mode**), so check what your ChatGPT settings offer.

*Steps checked on 14 December 2026, against Anthropic's and OpenAI's help pages. The assistants change often: if a step doesn't match what you see, follow your assistant's own help.*

### Any other assistant

Any assistant or app that supports the Model Context Protocol can connect: add a remote server with the address above, using "Streamable HTTP" and no authentication.

## What it can and can't do

- It answers from the latest released edition of every book. A new release reaches it within a day; changes accepted since then arrive with the next release.
- It only reads the rules, exactly as the books print them, and can't change them.
- It is told to say when the books don't cover a question rather than guess, but an assistant can still get things wrong: check the rule it links to.
- This server doesn't keep your questions or its searches for them, and its measurements don't include what you asked. On the way, requests pass through Cloudflare and the server's web proxy, which logs that a request came (its time and the app that sent it) but never what was asked. Your assistant keeps your conversation under its own privacy terms.
- It is rate-limited and capped, so at busy times your assistant may be asked to wait.
