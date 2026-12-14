"""Prometheus metrics (docs/architecture/monitoring.md). No tool arguments
and no client addresses are recorded."""

from prometheus_client import Counter, Gauge, Histogram

TOOL_CALLS = Counter(
    "chat_tool_calls",
    "Tool calls by tool and outcome (ok, tool_error, server_error).",
    ["tool", "outcome"],
)
TOOL_DURATION = Histogram(
    "chat_tool_call_duration_seconds",
    "How long tool calls take.",
    ["tool"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0),
)
INDEX_INFO = Gauge(
    "chat_index_info",
    "The edition of the rules being served (always 1).",
    ["edition", "commit"],
)
INDEX_ENTRIES = Gauge("chat_index_entries", "Entries in the rules index being served.")


def record(tool: str, outcome: str, seconds: float) -> None:
    TOOL_CALLS.labels(tool, outcome).inc()
    TOOL_DURATION.labels(tool).observe(seconds)


def set_index(edition: str, commit: str, entries: int) -> None:
    INDEX_INFO.labels(edition, commit).set(1)
    INDEX_ENTRIES.set(entries)
