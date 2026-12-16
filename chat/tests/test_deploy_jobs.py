"""The contribute database's restore Job (chat/deploy/manual/restore-contribute.yaml):
its script, run as written in the manifest, on temporary directories. The
backups themselves are the homelab's Longhorn snapshots and backups of the
volume (chat/deploy/pvc-contribute.yaml); here a copy of the data directory's
files stands in for one."""

from __future__ import annotations

import os
import shutil
import sqlite3
import stat
import subprocess
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from labyrinthe_chat.contribute import accounts
from labyrinthe_chat.contribute.db import Database

DEPLOY = Path(__file__).resolve().parents[1] / "deploy"


def script(manifest: str) -> str:
    doc = YAML(typ="safe").load((DEPLOY / manifest).read_text(encoding="utf-8"))
    spec = doc["spec"]
    pod = spec["jobTemplate"]["spec"]["template"]["spec"] if doc["kind"] == "CronJob" else spec["template"]["spec"]
    command = pod["containers"][0]["command"]
    assert command[:2] == ["python", "-c"]
    return command[2]


def run(manifest: str, data: Path, backup: Path, **env: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", script(manifest)],
        env={
            **os.environ,
            "DATA_DIR": str(data),
            "BACKUP_DIR": str(backup),
            "STAGE_DIR": str(backup.parent / "stage"),
            **env,
        },
        capture_output=True,
        text=True,
    )


def backup(data: Path, backups: Path) -> str:
    """What a Longhorn snapshot of the volume holds: the database's files as
    they are at that moment (crash-consistent), restored to a volume of its
    own."""
    for name in os.listdir(backups):
        os.remove(backups / name)
    for name in os.listdir(data):
        if name.startswith("contribute.sqlite") and not name.endswith("-shm"):
            shutil.copyfile(data / name, backups / name)
    return "contribute.sqlite"


def restore(data: Path, backups: Path, name: str) -> subprocess.CompletedProcess:
    return run("manual/restore-contribute.yaml", data, backups, BACKUP=name)


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


def populate(path: Path, email: str) -> None:
    """An account with a browser session and an MCP client's code and tokens."""
    db = Database(path)
    c = db.conn
    account = c.execute(
        "INSERT INTO accounts (provider, subject, email, created_at) VALUES ('google', ?, ?, 1)", (email, email)
    ).lastrowid
    c.execute("INSERT INTO sessions VALUES (?, 'account', ?, NULL, 1, 9999999999)", (f"s-{email}", account))
    c.execute("INSERT OR IGNORE INTO oauth_clients VALUES ('client', NULL, '{}', 1)")
    c.execute(
        "INSERT INTO oauth_codes VALUES (?, 'client', ?, 'g', 'https://x/cb', 1, 'c', 'r', 's', 9999999999, NULL)",
        (f"c-{email}", account),
    )
    c.execute(
        "INSERT INTO oauth_tokens VALUES (?, 'refresh', 'client', ?, 'g', 'r', 's', 9999999999, 5)", (f"t-{email}", account)
    )
    db.conn.close()


@pytest.fixture
def dirs(tmp_path: Path) -> tuple[Path, Path]:
    data, backups = tmp_path / "data", tmp_path / "backup"
    data.mkdir()
    backups.mkdir()
    return data, backups


def test_the_app_database_is_owner_only(tmp_path):
    Database(tmp_path / "contribute.sqlite").conn.close()
    assert mode(tmp_path / "contribute.sqlite") == 0o600


def test_restore_drops_sessions_and_tokens_and_keeps_the_newest_writes(dirs):
    data, backups = dirs
    db = data / "contribute.sqlite"
    populate(db, "a@example.org")
    name = backup(data, backups)
    # After the copy: another account, written by an app that is then killed,
    # so its writes are only in the -wal.
    code = f"""
import os, sqlite3
c = sqlite3.connect({str(db)!r}, isolation_level=None)
c.execute("PRAGMA journal_mode=WAL")
c.execute("PRAGMA wal_autocheckpoint=0")
c.execute("INSERT INTO accounts (provider, subject, email, created_at) VALUES ('google', 'b', 'b@example.org', 2)")
os._exit(9)
"""
    subprocess.run([sys.executable, "-c", code], check=False)
    assert (data / "contribute.sqlite-wal").exists()

    done = restore(data, backups, name)
    assert done.returncode == 0, done.stderr

    with sqlite3.connect(db) as c:
        assert c.execute("SELECT email FROM accounts").fetchall() == [("a@example.org",)]
        for table in ("sessions", "oauth_tokens", "oauth_codes"):
            assert c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0, table
        assert c.execute("SELECT COUNT(*) FROM oauth_clients").fetchone()[0] == 1
    with sqlite3.connect(f"{db}.before-restore") as c:
        assert sorted(r[0] for r in c.execute("SELECT email FROM accounts")) == ["a@example.org", "b@example.org"]
        assert c.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 1
    assert sorted(os.listdir(data)) == ["contribute.sqlite", "contribute.sqlite.before-restore"]
    assert mode(db) == 0o600 and mode(Path(f"{db}.before-restore")) == 0o600


def closures_and_suspensions_since_the_copy(data: Path, backups: Path) -> str:
    """a, b and c in the copy, c suspended; since: a closed (leaving a
    marker), b suspended, c's suspension lifted."""
    db = data / "contribute.sqlite"
    for who in ("a", "b", "c"):
        populate(db, f"{who}@example.org")
    live = Database(db)
    ids = {r["email"][0]: r["id"] for r in live.conn.execute("SELECT id, email FROM accounts")}
    accounts.suspend(live, ids["c"], "Spam.")
    live.conn.close()
    name = backup(data, backups)
    live = Database(db)
    accounts.suspend(live, ids["a"], "Abuse.")
    accounts.close(live, ids["a"], key=b"k" * 32)
    accounts.suspend(live, ids["b"], "Flood.")
    accounts.lift(live, ids["c"])
    live.conn.close()
    return name


def test_restore_reapplies_closures_and_suspensions_since_the_copy(dirs):
    data, backups = dirs
    name = closures_and_suspensions_since_the_copy(data, backups)
    done = restore(data, backups, name)
    assert done.returncode == 0, done.stderr
    assert "1 accounts closed again, 2 suspensions made or lifted" in done.stdout
    with sqlite3.connect(data / "contribute.sqlite") as c:
        rows = dict(c.execute("SELECT email, suspended_reason FROM accounts"))
        assert rows == {"b@example.org": "Flood.", "c@example.org": None}
        assert c.execute("SELECT suspended_reason FROM closed").fetchall() == [("Abuse.",)]


def test_restore_without_reconciling(dirs):
    data, backups = dirs
    name = closures_and_suspensions_since_the_copy(data, backups)
    done = run("manual/restore-contribute.yaml", data, backups, BACKUP=name, RECONCILE="0")
    assert done.returncode == 0, done.stderr
    with sqlite3.connect(data / "contribute.sqlite") as c:
        rows = dict(c.execute("SELECT email, suspended_reason FROM accounts"))
        assert rows == {"a@example.org": None, "b@example.org": None, "c@example.org": "Spam."}


def test_restore_over_a_damaged_database(dirs):
    data, backups = dirs
    db = data / "contribute.sqlite"
    populate(db, "a@example.org")
    name = backup(data, backups)
    db.write_bytes(b"not a database" * 100)
    done = restore(data, backups, name)
    assert done.returncode == 0, done.stderr
    assert "by hand" in done.stdout
    assert Path(f"{db}.before-restore").read_bytes() == b"not a database" * 100
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT email FROM accounts").fetchall() == [("a@example.org",)]


def test_restore_refuses_while_the_database_is_open(dirs):
    data, backups = dirs
    db = data / "contribute.sqlite"
    populate(db, "a@example.org")
    name = backup(data, backups)
    app = Database(db)  # the app, still running
    try:
        done = restore(data, backups, name)
    finally:
        app.conn.close()
    assert done.returncode != 0
    assert "in use" in done.stderr and "scale the contribute Deployment to 0" in done.stderr
    assert not (data / "contribute.sqlite.before-restore").exists()


def test_restore_into_an_empty_volume(dirs):
    data, backups = dirs
    populate(data / "contribute.sqlite", "a@example.org")
    name = backup(data, backups)
    os.remove(data / "contribute.sqlite")
    done = restore(data, backups, name)
    assert done.returncode == 0, done.stderr
    with sqlite3.connect(data / "contribute.sqlite") as c:
        assert c.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 1


def test_restore_keeps_what_the_snapshot_had_only_in_its_wal(dirs):
    # A snapshot taken while the app runs: its last writes are only in the -wal.
    data, backups = dirs
    db = data / "contribute.sqlite"
    populate(db, "a@example.org")
    code = f"""
import os, sqlite3
c = sqlite3.connect({str(db)!r}, isolation_level=None)
c.execute("PRAGMA journal_mode=WAL")
c.execute("PRAGMA wal_autocheckpoint=0")
c.execute("INSERT INTO accounts (provider, subject, email, created_at) VALUES ('google', 'b', 'b@example.org', 2)")
os._exit(9)
"""
    subprocess.run([sys.executable, "-c", code], check=False)
    assert (data / "contribute.sqlite-wal").exists()
    name = backup(data, backups)
    assert (backups / "contribute.sqlite-wal").exists()
    os.remove(db)
    os.remove(data / "contribute.sqlite-wal")
    (data / "contribute.sqlite-shm").unlink(missing_ok=True)
    backups.chmod(0o500)  # mounted read-only
    try:
        done = restore(data, backups, name)
    finally:
        backups.chmod(0o700)
    assert done.returncode == 0, done.stderr
    with sqlite3.connect(db) as c:
        assert sorted(r[0] for r in c.execute("SELECT email FROM accounts")) == ["a@example.org", "b@example.org"]
    assert sorted(os.listdir(backups)) == ["contribute.sqlite", "contribute.sqlite-wal"]  # untouched


def test_restore_names_what_the_volume_holds_when_the_database_isnt_there(dirs):
    data, backups = dirs
    (backups / "lost+found").mkdir()
    done = restore(data, backups, "contribute.sqlite")
    assert done.returncode != 0 and "lost+found" in done.stderr
