"""Probe the chat server as a player's assistant would (Rules in chat, #510;
docs/architecture/monitoring.md): open an MCP session, list the books, search,
and read a known entry, each within 2 seconds, then read which edition it
serves.

    python3 -I scripts/chat_probe.py https://rules.christiffer.com/mcp

Prints one JSON object, always, even when the server is down: {"ok", "at",
"edition", "checks": [{name, ok, seconds, error?}]}, and exits 1 when a check
failed. The edition comes from /readyz, beside /mcp; a server that names none
fails the "edition" check. Standard library only.

The session follows MCP's Streamable HTTP transport: `initialize`, then the
`notifications/initialized` notification, keeping the `Mcp-Session-Id` header
when the server gives one. A reply may be JSON or a `text/event-stream`, whose
`data:` lines carry the JSON-RPC messages.
"""

import datetime
import json
import sys
import time
import urllib.error
import urllib.request

LIMIT = 2.0  # seconds: the availability indicator's threshold
TIMEOUT = 10  # seconds: a request that takes longer fails
KNOWN_REF = "wizards-grimoire:teleport"
PROTOCOL = "2025-06-18"
USER_AGENT = "labyrinthe-chat-probe"


class Session:
    def __init__(self, url):
        self.url = url
        self.session_id = None
        self.next_id = 0

    def _post(self, message):
        headers = {
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "MCP-Protocol-Version": PROTOCOL,
            "User-Agent": USER_AGENT,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(self.url, data=json.dumps(message).encode(), headers=headers, method="POST")
        try:
            return urllib.request.urlopen(req, timeout=TIMEOUT)
        except urllib.error.HTTPError as e:
            body = e.read(300).decode("utf-8", "replace").strip()
            raise RuntimeError(f"HTTP {e.code}" + (f": {body}" if body else "")) from None

    def request(self, method, params=None):
        self.next_id += 1
        msg_id = self.next_id
        with self._post({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params or {}}) as r:
            if r.headers.get("Mcp-Session-Id"):
                self.session_id = r.headers["Mcp-Session-Id"]
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            reply = read_events(r, msg_id) if ctype == "text/event-stream" else json.load(r)
        if not isinstance(reply, dict) or reply.get("id") != msg_id:
            raise RuntimeError(f"no reply to {method}")
        if reply.get("error"):
            err = reply["error"]
            raise RuntimeError(err.get("message", "error") if isinstance(err, dict) else str(err))
        if "result" not in reply:
            raise RuntimeError(f"{method}: reply without a result")
        return reply["result"]

    def notify(self, method):
        with self._post({"jsonrpc": "2.0", "method": method}) as r:
            r.read()

    def tool(self, name, **arguments):
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        if not isinstance(result, dict):
            raise RuntimeError(f"{name}: malformed result")
        if result.get("isError"):
            content = result.get("content") or []
            text = next((c.get("text") for c in content if isinstance(c, dict) and c.get("text")), None)
            raise RuntimeError(f"{name}: " + (text or "error, with no message")[:200])
        structured = result.get("structuredContent")
        if not isinstance(structured, dict):
            raise RuntimeError(f"{name}: no structured content")
        return structured


def read_events(stream, msg_id):
    """The JSON-RPC response to msg_id in a text/event-stream: each event's
    data: lines joined, until the response arrives or the stream ends."""
    data = []

    def message():
        if not data:
            return None
        try:
            m = json.loads("\n".join(data))
        except ValueError:
            m = None
        data.clear()
        return m if isinstance(m, dict) and m.get("id") == msg_id else None

    for raw in stream:
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        if not line:
            if (m := message()) is not None:
                return m
        elif line.startswith("data:"):
            data.append(line[5:].removeprefix(" "))
    return message()


def check(name, fn):
    start = time.monotonic()
    try:
        fn()
        seconds = time.monotonic() - start
        ok = seconds <= LIMIT
        return {"name": name, "ok": ok, "seconds": round(seconds, 3), **({} if ok else {"error": f"slower than {LIMIT:g} s"})}
    except Exception as e:  # every failure is a failed check, never a crash
        return {"name": name, "ok": False, "seconds": round(time.monotonic() - start, 3), "error": f"{type(e).__name__}: {e}"[:300]}


def probe(url):
    s = Session(url)
    found = {}

    def initialize():
        result = s.request(
            "initialize",
            {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": USER_AGENT, "version": "1"}},
        )
        assert isinstance(result, dict) and result.get("protocolVersion"), "no protocol version"
        s.notify("notifications/initialized")

    def list_books():
        assert s.tool("list_books").get("books"), "no books"

    def search():
        assert s.tool("search", query="teleport", limit=3).get("results"), "no results"

    def read_entry():
        entry = s.tool("read_entry", ref=KNOWN_REF)
        assert entry.get("ref") == KNOWN_REF and entry.get("text"), "wrong entry"

    def edition():
        readyz = url.rsplit("/mcp", 1)[0] + "/readyz"
        req = urllib.request.Request(readyz, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = json.load(r)
        found["edition"] = body.get("edition") if isinstance(body, dict) else None
        assert found["edition"], "/readyz names no edition"

    checks = [check(n, f) for n, f in (("initialize", initialize), ("list_books", list_books), ("search", search), ("read_entry", read_entry), ("edition", edition))]
    return checks, found.get("edition")


def main():
    at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        checks, edition = probe(sys.argv[1])
    except Exception as e:
        checks, edition = [{"name": "probe", "ok": False, "seconds": 0, "error": f"{type(e).__name__}: {e}"[:300]}], None
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "at": at, "edition": edition, "checks": checks}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
