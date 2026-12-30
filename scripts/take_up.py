"""Take-up (#565): turn a request filed through Suggestions into a pull request.
See docs/architecture/take_up.md. The workflow `.github/workflows/take-up.yml`
runs it; the functions are pure and tested in chat/tests/test_take_up.py.

    take_up.py comment                       # the comment (env COMMENT): {"into": null | <pr>}
    take_up.py request --issue FILE --edits FILE   # the trusted request in an issue, as JSON
    take_up.py apply --request FILE --number N --root DIR [--sources sources.json] [--out DIR]
    take_up.py tidy FILE…                    # trailing whitespace and end of file, as the hooks fix them
    take_up.py credit                        # issues (JSON, stdin) -> "suggested by Ana and Ben, reported by Cy"

The issue is the JSON of the REST API (`user.login`, `user.type`, `body`) or
of `gh issue view --json author,body` (`author.login`, `author.is_bot`). A
request counts only from an issue the Labyrinthe suggestions bot opened
(`--bot`, default env SUGGESTIONS_BOT, else `labyrinthe-suggestions[bot]`):
anyone can write the hidden block into an issue by hand. `request` also
refuses an issue whose text anyone but the bot has edited (`--edits`: the
GraphQL issue's `lastEditedAt`, `editor` and `userContentEdits`), since the
hidden block could then say something other than the diff the committee
reads. `apply` takes the request `request` printed (the workflow's `check`
job passes it on as an artifact), never the issue again.

`apply` applies each change to the files under --root (main, or the branch
of the pull request it adds to), field by field: a field still worded as the
contributor read it (`before`) takes the new wording (`after`); a field main
has changed since is merged word by word, three ways, from `before`. Where the
two overlap, main's wording stays, and the change is listed as a conflict
(`conflicts.md`, for a comment on the pull request) and the pull request
marked "needs reconciling". A change to a file the edition's source map
(sources.json, from the release's rules index) doesn't name, or outside a
book's data and text, refuses the whole request.

`comment`, `request` and `credit` need only the standard library (the release
notes run `credit` with the system's Python); `apply` needs the chat
project's environment (`devbox run --config chat take-up …`), for the YAML
writer it shares with the suggestion checks.

Exit codes: 0 done; 2 a usage error; 3 refused (the message, on stderr and
in --out's refused.txt, is fit to post on the issue).
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "chat" / "src"))

from labyrinthe_chat import requests  # noqa: E402  (standard library only)
from labyrinthe_chat.requests import PROBLEM, SUGGESTION  # noqa: E402

DEFAULT_BOT = "labyrinthe-suggestions[bot]"
COMMAND = re.compile(r"/take-up(?:[ \t]+into:[ \t]*#([1-9][0-9]{0,8}))?[ \t]*")
# The files a suggestion may change: a book's data and text, never its
# chapters (.typ), the shared lib, the generated lists or the workflows.
EDITABLE = re.compile(r"books/(?!lib/)[a-z0-9]+(?:-[a-z0-9]+)*/(?:data|text)/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_-][A-Za-z0-9_.-]*\.(?:yaml|md)")
EDITION = re.compile(r"v[0-9]{2}\.[0-9]{2}\.[0-9]+(?:-[A-Za-z0-9.]+)?")
NEEDS_RECONCILING = "needs reconciling"


class Refused(Exception):
    """A request Take-up won't apply; the message is posted on the issue."""


# --- The comment -------------------------------------------------------------


def parse_comment(text: str) -> int | None:
    """The pull request a `/take-up into: #<n>` adds to, or None for a plain
    `/take-up`. Anything else, even on a line after it, is refused."""
    m = COMMAND.fullmatch(text.replace("\r\n", "\n").strip())
    if not m:
        raise Refused("Write `/take-up` alone, or `/take-up into: #<pull request>` to add this request to an open pull request.")
    return int(m.group(1)) if m.group(1) else None


# --- Trust -------------------------------------------------------------------


def from_bot(issue: dict, bot: str) -> bool:
    """Whether the issue was opened by the bot, as the REST API (`user`,
    "<slug>[bot]", type Bot) or gh (`author`, "app/<slug>", is_bot) gives its
    author. Neither form can be a person's login."""
    slug = bot.removesuffix("[bot]")
    user = issue.get("user")
    if isinstance(user, dict):
        return user.get("login") == f"{slug}[bot]" and user.get("type") == "Bot"
    author = issue.get("author")
    if isinstance(author, dict):
        return author.get("login") in (f"app/{slug}", f"{slug}[bot]") and author.get("is_bot") is True
    return False


def _is_bot_actor(actor, bot: str) -> bool:
    """A GraphQL actor (`login`, `__typename`) that is the bot: GraphQL gives
    an App's bot as "<slug>", type Bot (REST: "<slug>[bot]")."""
    slug = bot.removesuffix("[bot]")
    return isinstance(actor, dict) and actor.get("__typename") == "Bot" and actor.get("login") in (slug, f"{slug}[bot]")


EDITED = (
    "This issue's text has been edited since Suggestions filed it, so its request data can't be trusted and isn't taken up. "
    "Make the change in a pull request of your own, or ask the contributor to send it again."
)


def check_edits(edits: dict, bot: str) -> None:
    """Refuse an issue whose body anyone but the bot has edited. `edits` is
    the GraphQL answer for the issue (`data.repository.issue` with
    `lastEditedAt`, `editor { login __typename }` and `userContentEdits {
    totalCount nodes { editor { login __typename } } }`), or that issue
    object itself. Anything it can't tell refuses too."""
    issue = edits
    for key in ("data", "repository", "issue"):
        if isinstance(issue, dict) and key in issue:
            issue = issue[key]
    if not isinstance(issue, dict) or "lastEditedAt" not in issue or not isinstance(issue.get("userContentEdits"), dict):
        raise Refused("Whether this issue's text was edited can't be told, so its request isn't taken up.")
    history = issue["userContentEdits"]
    nodes = history.get("nodes") or []
    if not isinstance(history.get("totalCount", 0), int) or history.get("totalCount", 0) > len(nodes):
        raise Refused(EDITED)
    editors = [n.get("editor") if isinstance(n, dict) else None for n in nodes]
    if issue.get("lastEditedAt") is not None:
        editors.append(issue.get("editor"))
    if not all(_is_bot_actor(e, bot) for e in editors):
        raise Refused(EDITED)


def _checked(request: requests.Request) -> requests.Request:
    if request.kind != SUGGESTION:
        raise Refused("This is a problem report: it suggests no wording to take up. Make the change in a pull request of your own.")
    if not EDITION.fullmatch(request.edition):
        raise Refused(f"This request's edition isn't a release tag: {request.edition!r}.")
    return request


def trusted_request(issue: dict, bot: str, edits: dict | None = None) -> requests.Request:
    """The request in the issue's hidden block, from the bot's issues only,
    and (given `edits`) only if no one else has edited the issue's text."""
    if not from_bot(issue, bot):
        raise Refused("Only requests sent through Suggestions are taken up, and this issue wasn't filed by Suggestions. Make the change in a pull request of your own.")
    if edits is not None:
        check_edits(edits, bot)
    try:
        request = requests.parse(issue.get("body") or "")
    except requests.RequestError as e:
        raise Refused(f"This request's data can't be read ({e}), so it can't be taken up.") from None
    if request is None:
        raise Refused("This issue has no request data, so it can't be taken up. Make the change in a pull request of your own.")
    return _checked(request)


def request_from_json(data: dict) -> requests.Request:
    """A trusted request as `request` printed it (asdict), validated again."""
    try:
        known = requests.Request.__dataclass_fields__.keys() - {"changes"}
        request = requests.Request(
            changes=[requests.Change(**c) for c in data.get("changes", [])],
            **{k: v for k, v in data.items() if k in known},
        )
        requests.validate(request)
    except (TypeError, AttributeError, requests.RequestError) as e:
        raise Refused(f"This request's data can't be read ({e}), so it can't be taken up.") from None
    return _checked(request)


def credits(issues: list[dict], bot: str) -> list[tuple[str, str]]:
    """(kind, name) for the requests among a pull request's closed issues,
    each once, in order. A broken block or another author's issue gives none."""
    out: list[tuple[str, str]] = []
    for issue in issues:
        if not from_bot(issue, bot):
            continue
        try:
            request = requests.parse(issue.get("body") or "")
        except requests.RequestError:
            continue
        if request and request.credit.strip() and (request.kind, request.credit) not in out:
            out.append((request.kind, request.credit))
    return out


def load_issues(text: str) -> list[dict]:
    """Issues as a JSON list, or as JSON objects one after another (what `gh
    issue view --json` prints for each issue in turn)."""
    decoder, out, i = json.JSONDecoder(), [], 0
    while True:
        while i < len(text) and text[i].isspace():
            i += 1
        if i == len(text):
            return [x for x in out if isinstance(x, dict)]
        value, i = decoder.raw_decode(text, i)
        out += value if isinstance(value, list) else [value]


ZWSP = "​"
# What GitHub would turn into a link or a reference inside a name: a URL's
# "://", "www.", an issue ("#12", "GH-12", "owner/repo#12") or a commit's
# hash. A zero-width space breaks each; "@" mentions, HTML and Markdown are
# `requests._inline`'s.
_LINKISH = [
    (re.compile(r"://"), lambda m: ":" + ZWSP + "//"),
    (re.compile(r"(?i)\b(www)\."), lambda m: m.group(1) + ZWSP + "."),
    (re.compile(r"#(?=\d)"), lambda m: "#" + ZWSP),
    (re.compile(r"(?i)\b(gh)-(?=\d)"), lambda m: m.group(1) + ZWSP + "-"),
    (re.compile(r"(?i)\b([0-9a-f])([0-9a-f]{6,39})\b"), lambda m: m.group(1) + ZWSP + m.group(2)),
]


def credit_name(name: str) -> str:
    """A credited name, for Markdown on GitHub: its own Markdown and HTML
    escaped, and nothing in it a link, a mention or a reference."""
    for pattern, repl in _LINKISH:
        name = pattern.sub(repl, name)
    return requests._inline(name)


def credit_line(names: list[str]) -> str:
    """"A", "A and B", "A, B and C", each name made safe (credit_name)."""
    shown = [credit_name(n) for n in names]
    if len(shown) <= 1:
        return "".join(shown)
    return ", ".join(shown[:-1]) + " and " + shown[-1]


def credit_phrase(found: list[tuple[str, str]]) -> str:
    """"suggested by A and B", "reported by C", or both: what the release
    notes add after a pull request; "" when it credits no one."""
    parts = []
    for kind, verb in ((SUGGESTION, "suggested by"), (PROBLEM, "reported by")):
        names = [n for k, n in found if k == kind]
        if names:
            parts.append(f"{verb} {credit_line(names)}")
    return ", ".join(parts)


# --- Tidying -------------------------------------------------------------------


def tidy(text: str) -> str:
    """What the trailing-whitespace and end-of-file-fixer hooks make of a
    file: no spaces or tabs at the ends of lines, one newline at the end
    (none in an empty file)."""
    text = re.sub(r"[ \t]+(?=\r?\n|\Z)", "", text)
    text = text.rstrip("\r\n")
    return text + "\n" if text else ""


# --- Which files ---------------------------------------------------------------


def allowed_parts(sources: dict | None) -> set[tuple[str, str]] | None:
    """(file, field) for every part the source map names; a Markdown section
    as its key, "~n" after it for a repeated heading, "" for the text before
    the first heading (as checks.Part ids). None without a source map."""
    if sources is None:
        return None
    out = set()
    for rec in sources.values():
        for p in rec.get("parts", []):
            if "field" in p:
                out.add((p["file"], p["field"]))
            else:
                out.add((p["file"], (p.get("section") or "") + (f"~{p['n']}" if p.get("n", 1) > 1 else "")))
    return out


def check_files(request: requests.Request, parts: set[tuple[str, str]] | None) -> None:
    """Refuse the whole request if any change is to a file a suggestion can't
    change: outside a book's data and text, or not in the source map."""
    for c in request.changes:
        if not EDITABLE.fullmatch(c.file) or ".." in c.file.split("/"):
            raise Refused(f"This request changes `{c.file}`, which isn't a book's data or text file, so none of it is taken up.")
        if parts is not None and (c.file, c.field) not in parts:
            raise Refused(f"This request changes `{c.field}` in `{c.file}`, which the edition's source map doesn't list as wording a suggestion may change, so none of it is taken up.")


# --- Merging -----------------------------------------------------------------

TOKEN = re.compile(r"\s+|\w+|[^\w\s]", re.UNICODE)


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text)


def _hunks(base: list[str], other: list[str]) -> list[tuple[int, int, list[str]]]:
    ops = difflib.SequenceMatcher(None, base, other, autojunk=False).get_opcodes()
    return [(i1, i2, other[j1:j2]) for tag, i1, i2, j1, j2 in ops if tag != "equal"]


def merge3(base: str, ours: str, theirs: str) -> str | None:
    """A word-level three-way merge: our edits and theirs to the same base,
    both applied. None where they overlap (unless they make the same edit)."""
    if ours == base:
        return theirs
    if theirs == base or ours == theirs:
        return ours
    b = tokens(base)
    edits = [(i1, i2, rep, 0) for i1, i2, rep in _hunks(b, tokens(ours))]
    edits += [(i1, i2, rep, 1) for i1, i2, rep in _hunks(b, tokens(theirs))]
    edits.sort(key=lambda e: (e[0], e[1]))
    # Clusters of edits that overlap or touch: an insertion where the other
    # side edits, or two edits sharing a token, can't be told apart.
    clusters: list[list[tuple]] = []
    for e in edits:
        if clusters:
            end = max(x[1] for x in clusters[-1])
            if e[0] < end or (e[0] == end and (e[0] == e[1] or any(x[0] == x[1] for x in clusters[-1]))):
                clusters[-1].append(e)
                continue
        clusters.append([e])
    out: list[str] = []
    pos = 0
    for cl in clusters:
        start, end = min(e[0] for e in cl), max(e[1] for e in cl)
        out += b[pos:start]
        versions = []
        for side in (0, 1):
            mine = [e for e in cl if e[3] == side]
            if not mine:
                continue
            seg, p = [], start
            for i1, i2, rep, _ in mine:
                seg += b[p:i1] + rep
                p = i2
            versions.append(seg + b[p:end])
        if len(versions) == 2 and versions[0] != versions[1]:
            return None
        out += versions[0]
        pos = end
    out += b[pos:]
    return "".join(out)


# --- Applying ----------------------------------------------------------------


@dataclass
class Conflict:
    file: str
    field: str
    before: str  # as the contributor read it
    main: str  # as it is now, and stays
    after: str  # as the contributor would have it
    reason: str


@dataclass
class Result:
    files: dict[str, str] = field(default_factory=dict)  # changed files' new text, by path
    applied: list[str] = field(default_factory=list)  # "<file>#<field>"
    merged: list[str] = field(default_factory=list)  # of those, merged with main's changes
    unchanged: list[str] = field(default_factory=list)  # already as suggested
    conflicts: list[Conflict] = field(default_factory=list)

    @property
    def needs_reconciling(self) -> bool:
        return bool(self.conflicts)


def outcome(before: str, main: str, after: str) -> tuple[str | None, str]:
    """A field's new wording, and how: ("…", "applied" | "merged" |
    "unchanged"), or (None, "conflict")."""
    if main == after:
        return None, "unchanged"
    if main == before:
        return after, "applied"
    merged = merge3(before, main, after)
    if merged is None:
        return None, "conflict"
    return merged, "merged"


def apply_request(request: requests.Request, read, parts: set[tuple[str, str]] | None = None) -> Result:
    """Apply a trusted request to the files `read(path)` gives (None for a file
    that is gone). Raises Refused for a file a suggestion can't change."""
    from labyrinthe_chat.checks import Checker, Part, PartChange, SourceError, core, find_section, resolve
    from ruamel.yaml import YAML
    from ruamel.yaml.error import YAMLError

    check_files(request, parts)
    result = Result()
    texts: dict[str, str] = {}
    for c in request.changes:
        where = f"{c.file}#{c.field}"
        conflict = lambda reason, main="": result.conflicts.append(Conflict(c.file, c.field, c.before, main, c.after, reason))
        if c.file not in texts:
            text = read(c.file)
            if text is None:
                conflict("The file is no longer in the books.")
                continue
            texts[c.file] = text
        text = texts[c.file]
        if c.file.endswith(".md"):
            key, _, n = c.field.partition("~")
            sec = find_section(text, key or None, int(n) if n.isdigit() else 1)
            if sec is None:
                conflict("The section is no longer in the file.")
                continue
            lines = text.split("\n")
            a, b = core(lines, sec.start, sec.end)
            main = "\n".join(lines[a:b])
            part = Part(0, where, c.field, c.file, None, key or None, main, sec.heading, False, n=int(n) if n.isdigit() else 1)
        else:
            try:
                data = YAML(typ="safe", pure=True).load(text)
            except YAMLError:
                conflict("The file can't be read as it is on main.")
                continue
            found = resolve(data, c.field)
            if found is None or isinstance(found[1], bool) or not isinstance(found[1], (str, int, float)):
                conflict("The field is no longer in the file, or no longer holds wording.")
                continue
            value = found[1]
            number = None if isinstance(value, str) else type(value).__name__
            main = value.strip("\n") if isinstance(value, str) else str(value)
            part = Part(0, where, c.field, c.file, c.field, None, main, None, False, number=number)
        new, how = outcome(c.before, main, c.after)
        if how == "unchanged":
            result.unchanged.append(where)
            continue
        if how == "conflict":
            conflict("Main has changed the same words since the edition the suggestion was read in.", main)
            continue
        ch = PartChange(0, c.field, c.file, main, new)
        try:
            if c.file.endswith(".md"):
                texts[c.file] = Checker.apply_markdown(text, [(part, ch)])
            else:
                if part.number and not (re.fullmatch(r"[-+]?\d+", new) if part.number == "int" else re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", new)):
                    raise SourceError("not a number")
                texts[c.file] = Checker.apply_data(text, [(part, ch)])
        except SourceError:
            conflict("The new wording can't be written into the file as it is on main.", main)
            continue
        result.files[c.file] = texts[c.file]
        result.applied.append(where)
        if how == "merged":
            result.merged.append(where)
    return result


# --- What it says ------------------------------------------------------------


def conflicts_markdown(result: Result) -> str:
    """A pull request comment with each change that wasn't applied: main's
    wording and the suggestion's, as a diff (in a fence nothing in it can
    close, so the contributor's text is never Markdown)."""
    if not result.conflicts:
        return ""
    out = [
        f"**{NEEDS_RECONCILING.capitalize()}.** The books have changed since this suggestion was read, "
        "and these changes couldn't be applied. Main's wording is kept; reconcile them by hand.",
        "",
    ]
    for c in result.conflicts:
        shown = requests.Change(c.file, c.field, c.main or c.before, c.after)
        wording = requests._wording([shown]).removeprefix("### Wording\n")
        out += [f"- {c.reason}" + (" The diff is from main's wording to the suggestion's." if c.main else " The diff is from the wording as read to the suggestion's."), "", wording]
    return "\n".join(out).rstrip("\n") + "\n"


def pr_body(issue: int, request: requests.Request, result: Result) -> str:
    """A new pull request's body."""
    lines = [f"Closes #{issue}", "", f"Suggested by {credit_name(request.credit)}."]
    if result.needs_reconciling:
        lines += ["", f"**{NEEDS_RECONCILING.capitalize()}:** some changes couldn't be applied; see the comment below."]
    return "\n".join(lines) + "\n"


def pr_addition(issue: int, request: requests.Request, result: Result) -> str:
    """What `into:` adds to an open pull request's body."""
    lines = ["", f"Closes #{issue}: suggested by {credit_name(request.credit)}."]
    if result.needs_reconciling:
        lines.append(f"**{NEEDS_RECONCILING.capitalize()}** (#{issue}): see its comment below.")
    return "\n".join(lines) + "\n"


# --- The command line ----------------------------------------------------------


def _bot(args) -> str:
    return args.bot or os.environ.get("SUGGESTIONS_BOT") or DEFAULT_BOT


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--bot", help=f"the suggestions App's bot login (default: $SUGGESTIONS_BOT or {DEFAULT_BOT})")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("comment", help="parse $COMMENT")
    r = sub.add_parser("request", help="print the issue's trusted request")
    r.add_argument("--issue", type=Path, required=True, help="the issue, as the REST API gives it")
    r.add_argument("--edits", type=Path, required=True, help="the issue's edits, as GraphQL gives them (see check_edits)")
    a = sub.add_parser("apply", help="apply a trusted request (what `request` printed) to --root")
    a.add_argument("--request", type=Path, required=True)
    a.add_argument("--number", type=int, required=True, help="the issue's number")
    a.add_argument("--root", type=Path, required=True)
    a.add_argument("--sources", type=Path, help="the edition's sources.json")
    a.add_argument("--out", type=Path, help="where to write result.json, body.md, addition.md and conflicts.md (refused.txt if refused)")
    t = sub.add_parser("tidy", help="trim trailing whitespace and fix the end of each file, in place")
    t.add_argument("files", type=Path, nargs="*")
    sub.add_parser("credit", help="the credit for the issues on stdin (a JSON list, or objects one after another)")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "comment":
            print(json.dumps({"into": parse_comment(os.environ.get("COMMENT", ""))}))
        elif args.cmd == "request":
            issue = json.loads(args.issue.read_text(encoding="utf-8"))
            edits = json.loads(args.edits.read_text(encoding="utf-8"))
            print(json.dumps(asdict(trusted_request(issue, _bot(args), edits)), ensure_ascii=False))
        elif args.cmd == "credit":
            print(credit_phrase(credits(load_issues(sys.stdin.read()), _bot(args))))
        elif args.cmd == "tidy":
            for path in args.files:
                text = path.read_text(encoding="utf-8")
                if tidy(text) != text:
                    path.write_text(tidy(text), encoding="utf-8")
        elif args.cmd == "apply":
            request = request_from_json(json.loads(args.request.read_text(encoding="utf-8")))
            sources = json.loads(args.sources.read_text(encoding="utf-8")) if args.sources else None
            root = args.root.resolve()

            def read(path: str) -> str | None:
                p = (root / path).resolve()
                if not p.is_relative_to(root) or not p.is_file():
                    return None
                return p.read_text(encoding="utf-8")

            result = apply_request(request, read, allowed_parts(sources))
            for path, text in result.files.items():
                (root / path).write_text(text, encoding="utf-8")
            summary = {k: v for k, v in asdict(result).items() if k != "files"}
            summary["changed"] = sorted(result.files)
            summary["needs_reconciling"] = result.needs_reconciling
            if args.out:
                args.out.mkdir(parents=True, exist_ok=True)
                (args.out / "result.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
                (args.out / "body.md").write_text(pr_body(args.number, request, result), encoding="utf-8")
                (args.out / "addition.md").write_text(pr_addition(args.number, request, result), encoding="utf-8")
                (args.out / "conflicts.md").write_text(conflicts_markdown(result), encoding="utf-8")
            print(json.dumps(summary, ensure_ascii=False))
    except Refused as e:
        print(e, file=sys.stderr)
        if getattr(args, "out", None):  # for the workflow, whatever devbox does with the exit code
            args.out.mkdir(parents=True, exist_ok=True)
            (args.out / "refused.txt").write_text(f"{e}\n", encoding="utf-8")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
