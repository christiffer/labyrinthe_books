"""Contributors' accounts: sign-in, the credited name, the terms, closing,
suspension, browser sessions and the daily limits
(docs/product/books/suggestions/accounts/, limits.md).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import time
import unicodedata
from dataclasses import dataclass

from .db import Database

NAME_MIN, NAME_MAX = 2, 40
SUSPEND_REASON_MAX = 500
WINDOW = 24 * 60 * 60
PER_ACCOUNT = 20
PER_NEW_ACCOUNT = 3  # in an account's first week (product limits 1)
NEW_FOR = 7 * 24 * 60 * 60
PER_DAY = 200
KINDS = ("suggestion", "problem")

_EMAIL = re.compile(r"\S+@\S+\.\S+")
# A link or a domain ("https://…", "www.…", "example.com"): printed with the
# contributor's requests, take-up PRs and release notes, it would link there.
_LINK = re.compile(r"://|\bwww\.|[\w-]\.[a-z]{2,}(?:\b|/)")


def now() -> int:
    return int(time.time())


@dataclass(frozen=True)
class Account:
    id: int
    provider: str
    subject: str
    email: str
    name: str | None
    terms_version: str | None
    terms_at: int | None
    suspended_at: int | None
    suspended_reason: str | None
    created_at: int

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Account":
        return cls(**{f: row[f] for f in cls.__dataclass_fields__})

    @property
    def suspended(self) -> bool:
        return self.suspended_at is not None

    def missing(self, terms_version: str) -> list[str]:
        """What the account must do before it can send: "name", "terms"."""
        return [step for step, ok in (("name", self.name), ("terms", self.terms_version == terms_version)) if not ok]


def get(db: Database, account_id: int) -> Account | None:
    row = db.one("SELECT * FROM accounts WHERE id = ?", (account_id,))
    return Account.from_row(row) if row else None


def identity(provider: str, subject: str, key: bytes) -> str:
    """Who signed in, as a keyed hash: the anonymous marker's key. Keyed so
    that it can't be matched against a list of known accounts."""
    return hmac.new(key, f"{provider}:{subject}".encode(), hashlib.sha256).hexdigest()


def sign_in(
    db: Database, provider: str, subject: str, email: str, at: int | None = None, key: bytes = b""
) -> tuple[Account, bool]:
    """The account of a provider's user, created at their first sign-in
    (product sign_in 1), with the email address the provider gave this time.
    A new account takes over the anonymous marker its person left when they
    closed one: its suspension, and its sends of the last 24 hours (product
    suspension 3). Returns the account and whether it is new."""
    at = now() if at is None else at
    with db.tx() as c:
        c.execute("DELETE FROM closed WHERE suspended_at IS NULL AND last_at <= ?", (at - WINDOW,))
        row = c.execute("SELECT id FROM accounts WHERE provider = ? AND subject = ?", (provider, subject)).fetchone()
        if row:
            c.execute("UPDATE accounts SET email = ? WHERE id = ?", (email, row["id"]))
            account_id, created = row["id"], False
        else:
            cur = c.execute(
                "INSERT INTO accounts (provider, subject, email, created_at) VALUES (?, ?, ?, ?)",
                (provider, subject, email, at),
            )
            account_id, created = cur.lastrowid, True
            ident = identity(provider, subject, key)
            marker = c.execute("SELECT * FROM closed WHERE identity = ?", (ident,)).fetchone()
            if marker:
                c.execute(
                    "UPDATE accounts SET suspended_at = ?, suspended_reason = ? WHERE id = ?",
                    (marker["suspended_at"], marker["suspended_reason"], account_id),
                )
                ids = [int(i) for i in json.loads(marker["sent_ids"])]
                if ids:
                    c.execute(
                        f"UPDATE sent SET account_id = ? WHERE account_id IS NULL AND id IN ({','.join('?' * len(ids))})",
                        (account_id, *ids),
                    )
                c.execute("DELETE FROM closed WHERE identity = ?", (ident,))
    return get(db, account_id), created


class NameRefused(ValueError):
    """A credited name the rules refuse; the message says why."""


def normalise_name(raw: str) -> tuple[str, str]:
    """A credited name as stored, and its key for uniqueness (case-folded).
    Raises NameRefused when it breaks a rule."""
    name = " ".join(unicodedata.normalize("NFC", raw).split())
    if any(unicodedata.category(ch).startswith("C") for ch in name):
        raise NameRefused("The name can't contain control or invisible characters.")
    if not NAME_MIN <= len(name) <= NAME_MAX:
        raise NameRefused(f"The name must be {NAME_MIN} to {NAME_MAX} characters long.")
    key = unicodedata.normalize("NFKC", name).casefold()
    if _EMAIL.search(name) or _EMAIL.search(key):  # "ada＠example．com" too
        raise NameRefused("The name can't be an email address: it is printed with your suggestions.")
    if _LINK.search(key):
        raise NameRefused("The name can't be a web address: it is printed with your suggestions.")
    return name, key


def set_name(db: Database, account_id: int, raw: str) -> str:
    """Sets the credited name (product credit 2: later requests only).
    Returns the name stored; raises NameRefused."""
    name, key = normalise_name(raw)
    try:
        with db.tx() as c:
            c.execute("UPDATE accounts SET name = ?, name_key = ? WHERE id = ?", (name, key, account_id))
    except sqlite3.IntegrityError:
        raise NameRefused("Another contributor has that name. Please choose another.") from None
    return name


def agree_terms(db: Database, account_id: int, version: str, at: int | None = None) -> None:
    with db.tx() as c:
        c.execute(
            "UPDATE accounts SET terms_version = ?, terms_at = ? WHERE id = ?",
            (version, now() if at is None else at, account_id),
        )


def close(db: Database, account_id: int, at: int | None = None, key: bytes = b"") -> None:
    """Deletes the account and its sessions; its `sent` rows keep their issue
    numbers, unattributed (product privacy 2). A suspended account, or one
    that sent in the last 24 hours, leaves an anonymous marker (product
    privacy 3), so closing ends neither."""
    at = now() if at is None else at
    with db.tx() as c:
        row = c.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if row is None:
            return
        recent = [
            r["id"]
            for r in c.execute("SELECT id FROM sent WHERE account_id = ? AND at > ?", (account_id, at - WINDOW))
        ]
        if row["suspended_at"] is not None or recent:
            c.execute(
                "INSERT OR REPLACE INTO closed (identity, suspended_at, suspended_reason, sent_ids, last_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    identity(row["provider"], row["subject"], key),
                    row["suspended_at"],
                    row["suspended_reason"],
                    json.dumps(recent),
                    at,
                ),
            )
        c.execute("UPDATE sent SET account_id = NULL WHERE account_id = ?", (account_id,))
        c.execute("DELETE FROM sessions WHERE account_id = ?", (account_id,))
        c.execute("DELETE FROM accounts WHERE id = ?", (account_id,))


# --- suspension (the committee) -------------------------------------------------


def suspend(db: Database, account_id: int, reason: str, at: int | None = None) -> None:
    reason = " ".join(reason.split())
    if not reason:
        raise ValueError("A suspension needs a reason: the contributor is shown it.")
    if len(reason) > SUSPEND_REASON_MAX:
        raise ValueError(f"The reason must be at most {SUSPEND_REASON_MAX} characters.")
    with db.tx() as c:
        c.execute(
            "UPDATE accounts SET suspended_at = ?, suspended_reason = ? WHERE id = ?",
            (now() if at is None else at, reason, account_id),
        )


def lift(db: Database, account_id: int) -> None:
    with db.tx() as c:
        c.execute("UPDATE accounts SET suspended_at = NULL, suspended_reason = NULL WHERE id = ?", (account_id,))


@dataclass(frozen=True)
class AccountSummary:
    account: Account
    sent_last_day: int


def list_accounts(db: Database, at: int | None = None) -> list[AccountSummary]:
    since = (now() if at is None else at) - WINDOW
    rows = db.query(
        """SELECT a.*, (SELECT COUNT(*) FROM sent s WHERE s.account_id = a.id AND s.at > ?) AS recent
           FROM accounts a ORDER BY a.created_at DESC, a.id DESC""",
        (since,),
    )
    return [AccountSummary(Account.from_row(r), r["recent"]) for r in rows]


# --- sessions --------------------------------------------------------------------


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(
    db: Database, ttl: int, *, account_id: int | None = None, admin_login: str | None = None, at: int | None = None
) -> str:
    """A new session's token, for the cookie; only its hash is stored."""
    at = now() if at is None else at
    token = secrets.token_urlsafe(32)
    with db.tx() as c:
        c.execute("DELETE FROM sessions WHERE expires_at <= ?", (at,))
        c.execute(
            "INSERT INTO sessions (token_hash, kind, account_id, admin_login, created_at, expires_at) VALUES (?, ?, ?, ?, ?, ?)",
            (_hash(token), "account" if account_id is not None else "admin", account_id, admin_login, at, at + ttl),
        )
    return token


def session(db: Database, token: str, kind: str, at: int | None = None) -> sqlite3.Row | None:
    """A live session of that kind ("account" or "admin"), or None."""
    if not token:
        return None
    return db.one(
        "SELECT * FROM sessions WHERE token_hash = ? AND kind = ? AND expires_at > ?",
        (_hash(token), kind, now() if at is None else at),
    )


def end_session(db: Database, token: str) -> None:
    with db.tx() as c:
        c.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash(token),))


def session_hash(token: str) -> str:
    return _hash(token)


# --- limits (product limits) -------------------------------------------------------


@dataclass(frozen=True)
class Limits:
    per_account: int = PER_ACCOUNT
    per_new_account: int = PER_NEW_ACCOUNT
    new_for: int = NEW_FOR
    per_day: int = PER_DAY
    window: int = WINDOW


@dataclass(frozen=True)
class SendCheck:
    """Whether an account may send a request now. When it may not, `reason`
    says why, and `next_at` when the next one frees up (None while
    suspended)."""

    allowed: bool
    reason: str | None = None
    next_at: int | None = None


def _frees_at(db: Database, where: str, params: tuple, limit: int, since: int, window: int) -> int | None:
    """When a window of `limit` requests matching `where` has room again:
    None if it has room now, else when the oldest request that keeps it full
    leaves it."""
    row = db.one(
        f"SELECT at FROM sent WHERE {where} AND at > ? ORDER BY at DESC LIMIT 1 OFFSET ?",
        (*params, since, limit - 1),
    )
    return None if row is None else row["at"] + window


def can_send(db: Database, account: Account, limits: Limits = Limits(), at: int | None = None) -> SendCheck:
    if account.suspended:
        return SendCheck(False, f"This account is suspended: {account.suspended_reason}")
    at = now() if at is None else at
    since = at - limits.window
    new = at - account.created_at < limits.new_for
    per = min(limits.per_new_account, limits.per_account) if new else limits.per_account
    mine = _frees_at(db, "account_id = ?", (account.id,), per, since, limits.window)
    if mine is not None:
        if new:
            why = f"In its first week, an account sends at most {per} suggestions and reports a day."
        else:
            why = f"You have sent {per} suggestions and reports in the last 24 hours."
        return SendCheck(False, why, mine)
    everyone = _frees_at(db, "1 = 1", (), limits.per_day, since, limits.window)
    if everyone is not None:
        return SendCheck(False, "Suggestions and reports from everyone together have reached the total for the last 24 hours.", everyone)
    return SendCheck(True)


Accepting = bool | frozenset[str]
"""Who may send: True everyone, False no one (the terms are a draft), or the
email addresses (lower case) of the accounts that may send under draft terms
(ALLOW_DRAFT_TERMS with DRAFT_TERMS_ACCOUNTS: the committee's smoke test)."""


def accepts(accepting: Accepting, account: Account) -> bool:
    """Whether `accepting` lets this account send."""
    if isinstance(accepting, frozenset):
        return account.email.strip().lower() in accepting
    return bool(accepting)


def reserve(
    db: Database,
    account: Account,
    kind: str,
    terms_version: str,
    limits: Limits = Limits(),
    accepting: Accepting = True,
    at: int | None = None,
) -> tuple[int | None, SendCheck]:
    """The one gate before filing a request: the account has a name and has
    agreed the current terms, contributing is open to it (`accepting`: not
    while the terms are a draft, except for the accounts it names), it isn't suspended and both limits have room.
    Checks and counts the request in one transaction, so two sends at once
    can't both take the last place; returns the `sent` row's id to pass to
    `filed` once GitHub has the issue, or to `release` if it refused it."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    if not accepting:
        return None, SendCheck(False, "Contributing isn't open yet.")
    at = now() if at is None else at
    with db.tx() as c:
        row = c.execute("SELECT * FROM accounts WHERE id = ?", (account.id,)).fetchone()
        current = Account.from_row(row) if row else None
        if current is None:
            return None, SendCheck(False, "This account has been closed.")
        if not accepts(accepting, current):
            return None, SendCheck(False, "Contributing isn't open yet.")
        missing = current.missing(terms_version)
        if missing:
            what = " and ".join({"name": "choose a name", "terms": "agree the current terms"}[m] for m in missing)
            return None, SendCheck(False, f"Before sending, {what} on your account page.")
        check = can_send(db, current, limits, at)
        if not check.allowed:
            return None, check
        cur = c.execute("INSERT INTO sent (account_id, kind, at) VALUES (?, ?, ?)", (current.id, kind, at))
        return cur.lastrowid, check


def sent_since(db: Database, window: int = WINDOW, at: int | None = None) -> int:
    """Requests from everyone in the last `window` seconds (closed accounts'
    included): the day's total for chat_requests_day_total."""
    return db.one("SELECT COUNT(*) FROM sent WHERE at > ?", ((now() if at is None else at) - window,))[0]


def filed(db: Database, sent_id: int, issue_number: int) -> None:
    """Records the issue a reserved request became."""
    with db.tx() as c:
        c.execute("UPDATE sent SET issue_number = ? WHERE id = ?", (issue_number, sent_id))


def release(db: Database, sent_id: int) -> None:
    """Gives back a reserved place: GitHub refused the request, so it doesn't
    count."""
    with db.tx() as c:
        c.execute("DELETE FROM sent WHERE id = ? AND issue_number IS NULL", (sent_id,))


def record_sent(db: Database, account_id: int, kind: str, issue_number: int | None, at: int | None = None) -> None:
    """Counts a request that was filed (not one GitHub refused)."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    with db.tx() as c:
        c.execute(
            "INSERT INTO sent (account_id, kind, at, issue_number) VALUES (?, ?, ?, ?)",
            (account_id, kind, now() if at is None else at, issue_number),
        )
