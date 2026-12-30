#!/usr/bin/env python3
"""Put the Evolution books' original post-8th tables in today's form.

    original.py ORIGINAL_BOOKS TITLED_BOOKS

Used by scripts/original.sh. When those books were transcribed, a row of a
post-8th table was {index?, available, cost, description}, as the source prints
it. Every book's rows now have a title of their own beside the description
(#97), so the original's do too, or it couldn't be built, and every row would
show as changed. The words stay the original's: the title is taken from the
same row in TITLED_BOOKS, the books when titles were first given to the rows,
so that a title reworded since shows as changed. Where the description began with it ("Caste
Eta – The lowest of the low") it isn't printed twice.

It also moves the points each table of Evolution (Classes) needs from the
chapter's code to the data file they are in today, so that their changes show.

Uses only the standard library, plus yq (in devbox) to read and write YAML.
"""

import json
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path


def yq(expr, source, *flags):
    return subprocess.run(
        ["yq", *flags, expr], input=source, check=True, capture_output=True, text=True
    ).stdout


def load(path):
    return json.loads(yq(".", path.read_text(encoding="utf-8"), "-o=json"))


def words(text):
    return re.findall(r"\w+", str(text).lower())


def similarity(a, b):
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def rows_of(data):
    return data["entries"] if isinstance(data, dict) else data


def match(row, titled):
    """The row with a title that this one became, or None."""
    text = words(row["description"])
    best = max(
        titled,
        key=lambda c: similarity(text, words(c["title"] + " " + c.get("description", "")))
        + (0.5 if row.get("index") and row.get("index") == c.get("index") else 0),
        default=None,
    )
    if best is None:
        return None
    if row.get("index") and row.get("index") == best.get("index"):
        return best
    return best if similarity(text, words(best["title"] + " " + best.get("description", ""))) >= 0.5 else None


def convert(row, titled):
    now = match(row, titled)
    text = row["description"]
    if now:
        title = now["title"]
    elif "index" in row:
        title = row["index"].replace("!", ": ")
    else:
        title = re.split(r"\s+[–-]\s+|[.:;\n]", text)[0].strip("* ")
    # The title, then what separated it from the description.
    lead = re.match(r"[*_\s]*" + re.escape(title) + r"[*_\s]*(?:[–:.-]+[*_\s]*|\n+|$)", text, re.I)
    if lead:
        text = text[lead.end() :]
    out = {"title": title}
    if "index" in row:
        out["index"] = row["index"]
    out["stats"] = {"Available To": row["available"], "Cost": row["cost"]}
    if text:
        out["description"] = text
    return out


def move_thresholds(original):
    book = Path(original) / "evolution-classes"
    code = (book / "chapters/tables.typ").read_text(encoding="utf-8")
    block = re.search(r"#let thresholds = \((.*?)\)", code, re.S)
    out = book / "data/thresholds/post_8th.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(f"- {n}\n" for n in re.findall(r"\d+", block.group(1))), encoding="utf-8")
    load = 'load-data("/books/evolution-classes/data/thresholds/post_8th.yaml")'
    code = code[: block.start()] + "#let thresholds = " + load + code[block.end() :]
    (book / "chapters/tables.typ").write_text(code, encoding="utf-8")


def main(original, titled):
    move_thresholds(original)
    count = 0
    for path in sorted(Path(original).glob("evolution-*/data/tables/*.yaml")):
        data = load(path)
        rows = rows_of(data)
        if not any("available" in r for r in rows):
            continue
        now = Path(titled) / path.relative_to(original)
        now_rows = [r for r in rows_of(load(now)) if isinstance(r, dict)] if now.is_file() else []
        rows[:] = [convert(r, now_rows) for r in rows]
        header = path.read_text(encoding="utf-8").split("\n", 1)[0]
        body = yq(".", json.dumps(data, ensure_ascii=False), "-p=json", "-o=yaml")
        path.write_text(header + "\n" + body, encoding="utf-8")
        count += 1
    print(f"{count} post-8th tables put in today's form", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
