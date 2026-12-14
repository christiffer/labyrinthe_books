"""Probe the chat server as a player's assistant would (Rules in chat, #510;
docs/architecture/monitoring.md): list the books, search, and read a known
entry, each over MCP within 2 seconds, then read which edition it serves.

    python3 -I scripts/chat_probe.py https://rules.christiffer.com/mcp

Prints one JSON object: {"ok", "edition", "checks": [{name, ok, seconds,
error?}]}, and exits 1 when a check failed. The edition comes from /readyz,
beside /mcp. Standard library only.
"""

import json
import sys
import time
import urllib.error
import urllib.request

LIMIT = 2.0  # seconds: the availability indicator's threshold
KNOWN_REF = "wizards-grimoire:teleport"
HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
    "MCP-Protocol-Version": "2025-06-18",
    "User-Agent": "labyrinthe-chat-probe",
}


def rpc(url, method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}).encode()
    req = urllib.request.Request(url, data=body, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def tool(url, name, **arguments):
    reply = rpc(url, "tools/call", {"name": name, "arguments": arguments})
    if "error" in reply:
        raise RuntimeError(reply["error"].get("message", "error"))
    result = reply["result"]
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"][:200])
    return result


def check(name, fn):
    start = time.monotonic()
    try:
        fn()
        seconds = time.monotonic() - start
        ok = seconds <= LIMIT
        return {"name": name, "ok": ok, "seconds": round(seconds, 3), **({} if ok else {"error": "slower than 2 s"})}
    except (urllib.error.URLError, OSError, RuntimeError, KeyError, ValueError, AssertionError) as e:
        return {"name": name, "ok": False, "seconds": round(time.monotonic() - start, 3), "error": str(e) or type(e).__name__}


def main():
    url = sys.argv[1]

    def list_books():
        books = tool(url, "list_books")["structuredContent"]["books"]
        assert books, "no books"

    def search():
        results = tool(url, "search", query="teleport", limit=3)["structuredContent"]["results"]
        assert results, "no results"

    def read_entry():
        entry = tool(url, "read_entry", ref=KNOWN_REF)["structuredContent"]
        assert entry["ref"] == KNOWN_REF and entry["text"], "wrong entry"

    checks = [check("list_books", list_books), check("search", search), check("read_entry", read_entry)]
    edition = None
    try:
        readyz = url.rsplit("/mcp", 1)[0] + "/readyz"
        req = urllib.request.Request(readyz, headers={"User-Agent": HEADERS["User-Agent"]})
        with urllib.request.urlopen(req, timeout=10) as r:
            edition = json.load(r).get("edition")
    except (urllib.error.URLError, OSError, ValueError):
        pass
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "edition": edition, "checks": checks}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
