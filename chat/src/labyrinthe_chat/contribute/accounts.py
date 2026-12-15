"""Contributors' accounts: sign-in, the credited name, the terms, closing,
suspension, browser sessions and the daily limits
(docs/product/books/suggestions/accounts/, limits.md).
"""

from __future__ import annotations

import hashlib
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
PER_DAY = 200
KINDS = ("suggestion", "problem")

_EMAIL = re.compile(r"\S+@\S+\.\S+")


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


def sign_in(db: Database, provider: str, subject: str, email: str, at: int | None = None) -> tuple[Account, bool]:
    """The account of a provider's user, created at their first sign-in
    (product sign_in 1), with the email address the provider gave this time.
    Returns the account and whether it is new."""
    at = now() if at is None else at
    with db.tx() as c:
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


def close(db: Database, account_id: int) -> None:
    """Deletes the account and its sessions; its `sent` rows keep their issue
    numbers, unattributed (product privacy 2)."""
    with db.tx() as c:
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
    mine = _frees_at(db, "account_id = ?", (account.id,), limits.per_account, since, limits.window)
    if mine is not None:
        return SendCheck(
            False, f"You have sent {limits.per_account} suggestions and reports in the last 24 hours.", mine
        )
    everyone = _frees_at(db, "1 = 1", (), limits.per_day, since, limits.window)
    if everyone is not None:
        return SendCheck(False, "The server has taken all the suggestions and reports it can for today.", everyone)
    return SendCheck(True)


def reserve(
    db: Database,
    account: Account,
    kind: str,
    terms_version: str,
    limits: Limits = Limits(),
    accepting: bool = True,
    at: int | None = None,
) -> tuple[int | None, SendCheck]:
    """The one gate before filing a request: the account has a name and has
    agreed the current terms, contributing is open (`accepting`: not while
    the terms are a draft), it isn't suspended and both limits have room.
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
        missing = current.missing(terms_version)
        if missing:
            what = " and ".join({"name": "choose a name", "terms": "agree the current terms"}[m] for m in missing)
            return None, SendCheck(False, f"Before sending, {what} on your account page.")
        check = can_send(db, current, limits, at)
        if not check.allowed:
            return None, check
        cur = c.execute("INSERT INTO sent (account_id, kind, at) VALUES (?, ?, ?)", (current.id, kind, at))
        return cur.lastrowid, check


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
