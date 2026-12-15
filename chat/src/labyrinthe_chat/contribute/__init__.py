"""The contribute mode (MODE=contribute, docs/architecture/contributing.md):
contributors' accounts, Google sign-in, the account page, the daily limits,
and the committee's admin page.

Imported only in contribute mode, so that the reading side loads none of it.

  db.py        the SQLite database and its migrations
  accounts.py  accounts, credited names, terms, sessions, limits
  auth.py      signed cookies, Google OpenID Connect, GitHub OAuth
  web.py       the Starlette app: the account and admin pages
"""
