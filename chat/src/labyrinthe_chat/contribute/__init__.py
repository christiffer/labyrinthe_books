"""The contribute mode (MODE=contribute, docs/architecture/contributing.md):
contributors' accounts, Google sign-in, the account page, the daily limits,
the committee's admin page, and suggesting from chat and filing (#563).

Imported only in contribute mode, so that the reading side loads none of it.

  db.py        the SQLite database and its migrations
  accounts.py  accounts, credited names, terms, sessions, limits
  auth.py      signed cookies, Google OpenID Connect, GitHub OAuth
  oauth.py     the authorization server for MCP clients (#563)
  tools.py     the contributor's MCP tools on /contribute/mcp
  filing.py    drafts, and filing a request (the gate, GitHub, the metrics)
  github.py    the filing GitHub App's client
  dev.py       the test mode (DEV_NO_AUTH): no sign-in, filing to files
  web.py       the app: the MCP endpoint, the authorization server, and the
               account, consent, confirm and admin pages
"""
