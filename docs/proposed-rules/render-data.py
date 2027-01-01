"""Convert the draft register to blocks for the shared Typst components.

The Markdown register remains the single editable source. No rules are copied
into the publishing catalogue. Unsupported table structures fail explicitly.
"""
import json
import re
import sys
from pathlib import Path


def table_rows(lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    if len(rows) < 3 or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Malformed review table: " + str(lines)[:600])
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[1]):
        raise ValueError("Expected Markdown table separator")
    return rows[0], rows[2:]


def ability(title, description, available, cost, maximum=None, table=None):
    # A purchase cap belongs in the cost cell, on its own line. Some
    # four-column source tables spell it out in a standalone sentence.
    if cost.endswith("*") and not maximum:
        match = re.search(r"\bMaximum (\d+) purchases\.", description)
        if match:
            maximum = match.group(1)
            description = (description[:match.start()] + description[match.end():]).strip()
    if maximum and maximum != "—":
        cost = f"{cost}\n(Max {maximum})"
    stats = {"Available To": available, "Cost": cost}
    row = {"title": title, "description": description, "stats": stats}
    if table is not None:
        row["table"] = table
    return row


def blocks(source):
    # The shared book() supplies the real, linked outline. Omit the old
    # manually maintained contents (the actual book headings are retained).
    source = re.sub(r"(?ms)^## Contents\n.*?^---\n", "", source, count=1)
    lines = source.splitlines()
    output, pending = [], []
    heading = ""

    def flush():
        if pending:
            body = "\n".join(pending).strip()
            if body:
                output.append({"kind": "prose", "text": body})
            pending.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("# ") or line.strip() == "---":
            flush()
            continue
        match = re.fullmatch(r"(#{2,5}) (.+)", line)
        if match:
            flush()
            heading = match.group(2)
            level = len(match.group(1)) - 1
            # The review instructions, template and register share a chapter.
            if heading == "How to use this book":
                level = 2
            if heading in ("Statuses", "Proposal entry template", "Proposal index"):
                level = 2
            output.append({"kind": "heading", "level": level, "title": heading})
            continue
        cover = re.fullmatch(r"!\[(Cover proof sheet [1-3] of 3)\]\(assets/(cover-preview-[1-3]\.jpg)\)", line)
        if cover:
            flush()
            output.append({"kind": "cover-proof", "caption": cover.group(1), "file": cover.group(2)})
            continue
        if line == "**Post-8th Great Ogre abilities**":
            flush()
            output.append({"kind": "heading", "level": 4, "title": "Post-8th Great Ogre abilities"})
            continue
        if re.match(r"^\*\*(?:Existing rule|Proposed rule|Existing Recovery|Proposed additions)[^*]*\*\*", line) and (i == len(lines) or not lines[i].strip()):
            flush()
            output.append({"kind": "review-label", "text": line})
            continue
        if line == "<!-- review-power -->":
            flush()
            stats = {}
            while i < len(lines):
                match = re.fullmatch(r"\*\*([^*]+):\*\*\s*(.*)", lines[i])
                if not match:
                    break
                stats[match.group(1)] = match.group(2)
                i += 1
            body = []
            while i < len(lines) and lines[i] != "<!-- /review-power -->":
                body.append(lines[i])
                i += 1
            if i == len(lines) or not stats:
                raise ValueError("Malformed power comparison")
            i += 1
            output.append({"kind": "review-power", "stats": stats, "description": "\n".join(body).strip()})
            continue
        if not line.startswith("|"):
            pending.append(line)
            continue
        flush()
        table_lines = [line]
        while i < len(lines) and lines[i].startswith("|"):
            table_lines.append(lines[i])
            i += 1
        columns, rows = table_rows(table_lines)
        if columns == ["Title", "Description", "Available To", "Cost"]:
            output.append({
                "kind": "abilities", "table": heading,
                "rows": [ability(*row) for row in rows],
            })
        elif columns == ["Table", "Ability", "Cost", "Max."]:
            # The original warrior register has a cost table plus separate
            # descriptions. Pair by exact title, then group by table number.
            while i < len(lines) and not lines[i].strip():
                i += 1
            if lines[i] != "##### Ability descriptions":
                raise ValueError("Expected warrior ability descriptions")
            i += 1
            descriptions = {}
            while i < len(lines):
                if lines[i].startswith("**Review notes:**"):
                    break
                if lines[i].strip():
                    match = re.fullmatch(r"\*\*(.+?):\*\* (.+)", lines[i])
                    if not match:
                        raise ValueError("Unexpected warrior description: " + lines[i])
                    descriptions[match.group(1)] = match.group(2)
                i += 1
            if len(descriptions) != len(rows) or set(descriptions) != {row[1] for row in rows}:
                raise ValueError("Warrior table and description titles differ")
            for number in dict.fromkeys(row[0] for row in rows):
                title = "Table " + number
                output.append({"kind": "heading", "level": 4, "title": title})
                output.append({
                    "kind": "abilities", "table": title,
                    "rows": [
                        ability(name, descriptions[name], "Warrior subclasses", cost, maximum)
                        for table, name, cost, maximum in rows if table == number
                    ],
                })
        elif columns == ["Availability", "Ability", "Effect", "Cost", "Table", "Max purchases"]:
            output.append({"kind": "heading", "level": 4, "title": "Post-6th and post-8th Bronze Golem abilities"})
            output.append({
                "kind": "abilities", "table": "Bronze Golem abilities",
                "rows": [ability(name, desc, available, cost, maximum, table)
                         for available, name, desc, cost, table, maximum in rows],
            })
        elif columns in (["Ability", "Effect", "Cost", "Table", "Max purchases"],
                         ["Post-8th ability", "Effect", "Cost", "Table", "Max"]):
            race = heading.split(" — ", 1)[-1]
            if race == "Fire Demon":
                output.append({"kind": "heading", "level": 4, "title": "Post-8th Fire Demon abilities"})
            output.append({
                "kind": "abilities", "table": race + " abilities",
                "rows": [ability(name, desc, "Post-8th " + race, cost, maximum, table)
                         for name, desc, cost, table, maximum in rows],
            })
        else:
            # Use the same shared general-purpose table component as the
            # published books. The few wide tables need explicit proportions.
            widths = {
                ("Status", "Meaning"): [1, 3],
                ("ID", "Title", "Target book", "Status", "Revision", "Approval reference", "Integration reference"): [1.25, 2.5, 2.05, 1.0, 0.75, 1.3, 1.15],
                ("Level", "Abilities", "Cost"): [1, 7, 1.4],
                ("Level", "Life", "Abilities", "Cost"): [1, 1.2, 6, 1.4],
                ("Availability", "Ability", "Effect", "Cost", "Table", "Max purchases"): [1.5, 1.7, 3.5, 0.8, 1.0, 0.9],
                ("Ability", "Effect", "Cost", "Table", "Max purchases"): [2, 4.8, 0.9, 0.9, 1],
                ("Post-8th ability", "Effect", "Cost", "Table", "Max"): [2, 4.8, 0.9, 0.9, 1],
            }
            table = {"columns": columns, "rows": rows}
            if columns[0] == "ID":
                table["columns"] = ["ID", "Title", "Target book", "Status", "Rev.", "Approval", "Merged"]
            if tuple(columns) in widths:
                table["widths"] = widths[tuple(columns)]
            output.append({"kind": "table", "data": table})
    flush()
    return output


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    Path(sys.argv[2]).write_text(
        json.dumps({"blocks": blocks(source), "edition": re.search(r"Working draft (.+?) · (.+?)\*\*", source).group(1), "date": re.search(r"Working draft (.+?) · (.+?)\*\*", source).group(2)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
