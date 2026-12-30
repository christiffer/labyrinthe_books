"""Prometheus metrics (docs/architecture/monitoring.md). No tool arguments
and no client addresses are recorded.

Every `tools/call` request that reaches /mcp is counted once, measured from
its arrival (app.McpGate), with one of these outcomes:

  ok            answered
  tool_error    answered with an error the tool gave (an unknown ref, say)
  invalid_args  refused before the tool ran: bad arguments, an unknown tool,
                a malformed request
  server_error  the server failed
  overloaded    refused at once with a 503: MAX_CONCURRENT_REQUESTS were
                already in flight
"""

from prometheus_client import Counter, Gauge, Histogram

OUTCOMES = ("ok", "tool_error", "invalid_args", "server_error", "overloaded")

# The tool label of a call to a tool that doesn't exist: the name the client
# sent isn't recorded, so that the label's values stay few.
UNKNOWN_TOOL = "unknown"

TOOL_CALLS = Counter(
    "chat_tool_calls",
    "Tool calls by tool and outcome (" + ", ".join(OUTCOMES) + ").",
    ["tool", "outcome"],
)
TOOL_DURATION = Histogram(
    "chat_tool_call_duration_seconds",
    "How long tool calls take, from the request's arrival to its answer.",
    ["tool", "outcome"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0),
)
REQUESTS_OVERLOADED = Counter(
    "chat_requests_overloaded",
    "Requests to /mcp of any method refused with a 503 because MAX_CONCURRENT_REQUESTS were in flight.",
)
IN_FLIGHT = Gauge("chat_requests_in_flight", "Requests to /mcp being served.")
INDEX_INFO = Gauge(
    "chat_index_info",
    "The edition of the rules being served (always 1).",
    ["edition", "commit"],
)
INDEX_ENTRIES = Gauge("chat_index_entries", "Entries in the rules index being served.")


def precreate(tools: list[str]) -> None:
    """Create every tool and outcome series at zero, so that each exists
    before its first call (an alert on server_error relies on it)."""
    for tool in [*tools, UNKNOWN_TOOL]:
        for outcome in OUTCOMES:
            TOOL_CALLS.labels(tool, outcome)
            TOOL_DURATION.labels(tool, outcome)


def record(tool: str, outcome: str, seconds: float) -> None:
    TOOL_CALLS.labels(tool, outcome).inc()
    TOOL_DURATION.labels(tool, outcome).observe(seconds)


def set_index(edition: str, commit: str, entries: int) -> None:
    INDEX_INFO.labels(edition, commit).set(1)
    INDEX_ENTRIES.set(entries)


# --- contribute mode (docs/architecture/monitoring.md, Contributing) -------------
#
# Each try at filing a request, by kind ("suggestion" or "problem") and outcome:
#
#   ok             filed: the issue exists
#   github_error   GitHub refused it or couldn't be reached (nothing counted;
#                  the draft stays, to send again)
#   limited        over the account's or everyone's daily limit
#   suspended      the account is suspended
#   not_ready      the account has no name or hasn't agreed the current terms,
#                  or contributing isn't open (the terms are still a draft)
#   checks_failed  the draft failed its checks, or can't be written as a request
#   not_agreed     the contributor said no, or dismissed the question
#
# No suggestion text, name or address is ever a label.

FILING_KINDS = ("suggestion", "problem")
FILING_OUTCOMES = ("ok", "github_error", "limited", "suspended", "not_ready", "checks_failed", "not_agreed")

REQUESTS_FILED = Counter(
    "chat_requests_filed",
    "Tries at filing a suggestion or problem report, by kind and outcome (" + ", ".join(FILING_OUTCOMES) + ").",
    ["kind", "outcome"],
)
REQUESTS_DAY = Gauge(
    "chat_requests_day_total",
    "Requests filed by everyone in the last 24 hours (against chat_requests_day_limit).",
)
REQUESTS_DAY_LIMIT = Gauge("chat_requests_day_limit", "MAX_REQUESTS_PER_DAY: requests from everyone per rolling 24 hours.")


def precreate_filing(limit: int, day_total) -> None:
    """Create every filing series at zero, and read the day's total at each
    scrape (`day_total`: a function that counts it)."""
    for kind in FILING_KINDS:
        for outcome in FILING_OUTCOMES:
            REQUESTS_FILED.labels(kind, outcome)
    REQUESTS_DAY_LIMIT.set(limit)
    REQUESTS_DAY.set_function(day_total)


def record_filing(kind: str, outcome: str) -> None:
    REQUESTS_FILED.labels(kind, outcome).inc()
