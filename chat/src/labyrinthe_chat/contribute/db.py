"""The contribute mode's SQLite database: one file (DB_PATH), one writer (the
single replica), WAL journal.

The schema is a list of migrations, applied in order and counted in SQLite's
`user_version`: a change to the schema is a new migration appended to
MIGRATIONS, never an edit of one already released.

Times are whole seconds since the Unix epoch, UTC.
"""

from __future__ import annotations

import contextlib
import os
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS: list[str] = [
    # 1: accounts, the requests each has sent, and browser sessions.
    """
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider TEXT NOT NULL,
        subject TEXT NOT NULL,
        email TEXT NOT NULL,
        name TEXT,
        name_key TEXT UNIQUE,
        terms_version TEXT,
        terms_at INTEGER,
        suspended_at INTEGER,
        suspended_reason TEXT,
        created_at INTEGER NOT NULL,
        UNIQUE (provider, subject)
    );
    CREATE TABLE sent (
        id INTEGER PRIMARY KEY,
        account_id INTEGER REFERENCES accounts (id) ON DELETE SET NULL,
        kind TEXT NOT NULL CHECK (kind IN ('suggestion', 'problem')),
        at INTEGER NOT NULL,
        issue_number INTEGER
    );
    CREATE INDEX sent_at ON sent (at);
    CREATE INDEX sent_account_at ON sent (account_id, at);
    CREATE TABLE sessions (
        token_hash TEXT PRIMARY KEY,
        kind TEXT NOT NULL CHECK (kind IN ('account', 'admin')),
        account_id INTEGER REFERENCES accounts (id) ON DELETE CASCADE,
        admin_login TEXT,
        created_at INTEGER NOT NULL,
        expires_at INTEGER NOT NULL,
        CHECK ((kind = 'account') = (account_id IS NOT NULL)),
        CHECK ((kind = 'admin') = (admin_login IS NOT NULL))
    );
    CREATE INDEX sessions_expires ON sessions (expires_at);
    -- The anonymous marker of a closed account that was suspended or had
    -- sent in the last 24 hours (product suspension 3, privacy 3): no email
    -- or name, only a keyed hash of who signed in.
    CREATE TABLE closed (
        identity TEXT PRIMARY KEY,
        suspended_at INTEGER,
        suspended_reason TEXT,
        sent_ids TEXT NOT NULL,
        last_at INTEGER NOT NULL
    );
    """,
    # 2 (#563): the MCP clients' OAuth: registered clients, authorization
    # codes and tokens. Secrets, codes and tokens are stored as SHA-256
    # hashes only. Closing an account deletes its codes and tokens.
    """
    CREATE TABLE oauth_clients (
        client_id TEXT PRIMARY KEY,
        secret_hash TEXT,
        metadata TEXT NOT NULL,
        created_at INTEGER NOT NULL
    );
    CREATE TABLE oauth_codes (
        code_hash TEXT PRIMARY KEY,
        client_id TEXT NOT NULL REFERENCES oauth_clients (client_id) ON DELETE CASCADE,
        account_id INTEGER NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
        grant_id TEXT NOT NULL,
        redirect_uri TEXT NOT NULL,
        redirect_explicit INTEGER NOT NULL,
        challenge TEXT NOT NULL,
        resource TEXT NOT NULL,
        scopes TEXT NOT NULL,
        expires_at INTEGER NOT NULL,
        used_at INTEGER
    );
    CREATE INDEX oauth_codes_expires ON oauth_codes (expires_at);
    CREATE TABLE oauth_tokens (
        token_hash TEXT PRIMARY KEY,
        kind TEXT NOT NULL CHECK (kind IN ('access', 'refresh')),
        client_id TEXT NOT NULL REFERENCES oauth_clients (client_id) ON DELETE CASCADE,
        account_id INTEGER NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
        grant_id TEXT NOT NULL,
        resource TEXT NOT NULL,
        scopes TEXT NOT NULL,
        expires_at INTEGER NOT NULL
    );
    CREATE INDEX oauth_tokens_grant ON oauth_tokens (grant_id);
    CREATE INDEX oauth_tokens_expires ON oauth_tokens (expires_at);
    CREATE INDEX oauth_tokens_client ON oauth_tokens (client_id);
    """,
    # 3: a rotated refresh token is kept, marked used, so that presenting it
    # again revokes its grant.
    """
    ALTER TABLE oauth_tokens ADD COLUMN used_at INTEGER;
    """,
]


class Database:
    """One connection, shared by the app's handlers behind a lock: the
    contribute mode serves a few people at a time, and each query takes
    well under a millisecond."""

    def __init__(self, path: str | Path) -> None:
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path), check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA busy_timeout = 5000")
        if str(path) != ":memory:":
            # It holds email addresses: its owner's only, and SQLite gives its
            # -wal and -shm files the same mode.
            with contextlib.suppress(OSError):
                os.chmod(path, 0o600)
            self.conn.execute("PRAGMA journal_mode = WAL")
        self.migrate()

    @property
    def version(self) -> int:
        return self.conn.execute("PRAGMA user_version").fetchone()[0]

    def migrate(self) -> None:
        with self.lock:
            current = self.version
            if current > len(MIGRATIONS):
                raise RuntimeError(f"database schema {current} is newer than this server's ({len(MIGRATIONS)})")
            for number, sql in enumerate(MIGRATIONS[current:], start=current + 1):
                # executescript commits first, so the migration and its
                # version are one transaction of their own.
                try:
                    self.conn.executescript(f"BEGIN IMMEDIATE;\n{sql}\nPRAGMA user_version = {number};\nCOMMIT;")
                except sqlite3.Error:
                    if self.conn.in_transaction:
                        self.conn.execute("ROLLBACK")
                    raise

    @contextmanager
    def tx(self) -> Iterator[sqlite3.Connection]:
        """A write transaction: committed when the block ends, rolled back
        if it raises."""
        with self.lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                yield self.conn
            except BaseException:
                self.conn.execute("ROLLBACK")
                raise
            self.conn.execute("COMMIT")

    def query(self, sql: str, params: tuple | dict = ()) -> list[sqlite3.Row]:
        with self.lock:
            return self.conn.execute(sql, params).fetchall()

    def one(self, sql: str, params: tuple | dict = ()) -> sqlite3.Row | None:
        with self.lock:
            return self.conn.execute(sql, params).fetchone()

    def ping(self) -> bool:
        try:
            return self.one("SELECT 1")[0] == 1
        except sqlite3.Error:
            return False

    def close(self) -> None:
        self.conn.close()
