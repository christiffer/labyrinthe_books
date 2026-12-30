"""Check each class's "at 8th level" section against its by-level tables.

    python3 -I scripts/check_at_8th.py <json-dir>

Run it through scripts/check-at-8th.sh, which writes each class file that has an
`at_8th` section into <json-dir> as JSON (books/a/b.yaml -> books__a__b.yaml.json).

By level, a value is the last one given at or before 8th level, in a column of
its own:
  life          "Total Body" and "Per Location", or "Life" ("47/16")
  dexterity AC  "Dexterity AC" or "DAC", or a line "DAC 4" in any column
  power         "Mana", "Spirits", "EP" or "Earthpower", or eight times the
                "Base 5 spirits per level" of the class's restrictions
Each must be in both places or in neither. A skill slot at skill level n is
gained at level 9 - n, so that level's row must name the skill, or hold as many
choices ("One standard skill", "Two standard skills") as there are slots.
"""

import collections
import json
import pathlib
import re
import sys

NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4}
POWER = {"mana": ("mana",), "spirits": ("spirits",), "earthpower": ("ep", "earthpower")}


def by_level_rows(data):
    """[(level, {column: cell})] of every by-level table, in order."""
    rows = [(r["level"], {k: str(v) for k, v in r.items() if k != "level"}) for r in data.get("levels", [])]
    for t in data.get("tables", []):
        if t.get("by_level"):
            for r in t["rows"]:
                m = re.match(r"\d+", str(r[0]))
                if m is None:
                    raise ValueError(f"a by_level table's row doesn't start with a level: {r}")
                # Two columns may have the same (or no) title.
                cells = {}
                for name, cell in zip(t["columns"][1:], r[1:]):
                    name = name.strip().lower()
                    cells[name] = f"{cells[name]}\n{cell}" if name in cells else str(cell)
                rows.append((int(m[0]), cells))
    return rows


def last(rows, *columns):
    """The last value given in one of the columns at or before 8th level."""
    found = [(level, cells[c].strip()) for level, cells in rows for c in columns if level <= 8 and cells.get(c, "").strip()]
    return max(found, key=lambda f: f[0])[1] if found else None


def lines(cells):
    """Each line of a row's cells, without Markdown's line-break backslashes."""
    return [line.strip().rstrip("\\").strip() for cell in cells.values() for line in cell.split("\n")]


def words(text):
    return re.sub(r"[^a-z0-9+]+", " ", text.lower()).strip()


def choices(cells, name):
    """How many skills called `name` ("standard skill") a row lets one choose."""
    pattern = rf"(?:\b({'|'.join(NUMBERS)}) )?\b{re.escape(words(name))}s?\b"
    return sum(NUMBERS.get(m[1], 1) for line in lines(cells) for m in re.finditer(pattern, words(line)))


def check(data):
    """What is wrong with one class, a message each."""
    at = data["at_8th"]
    rows = by_level_rows(data)
    if not rows:
        return ["at_8th needs the class's by-level tables: mark them `by_level: true`"]
    errors = []

    def compare(what, here, there):
        if here != there:
            show = lambda v: "none" if v is None else v
            errors.append(f"{what} is {show(here)} in at_8th, but {show(there)} at 8th level in the by-level tables")

    body, location = last(rows, "total body"), last(rows, "per location")
    life = f"{body}/{location}" if body and location else re.sub(r"\s", "", last(rows, "life") or "") or None
    compare("life", at.get("life"), life)

    dac = last(rows, "dexterity ac", "dac")
    if dac is None:
        found = [(level, m[1]) for level, cells in rows for line in lines(cells) if (m := re.fullmatch(r"DAC ?(\d+)", line))]
        dac = max(found, key=lambda f: f[0])[1] if found else None
    compare("dexterity AC", None if "dexterity_ac" not in at else str(at["dexterity_ac"]), dac)

    for power, columns in POWER.items():
        there = last(rows, *columns)
        if there is None:
            base = [m for r in data.get("restrictions", []) if (m := re.search(rf"Base (\d+) {power.rstrip('s')}s? per level", r, re.I))]
            there = str(8 * int(base[0][1])) if base else None
        here = at.get("power", {}).get(power)
        compare(power, None if here is None else str(here), there)

    levels = {}
    for level, cells in rows:
        levels.setdefault(level, []).append(cells)
    skills = at.get("skills", [])
    for s in skills:
        gained = 9 - s["level"]
        if "skill" in s and not any(f" {words(s['skill'])} " in f" {words(line)} " for cells in levels.get(gained, []) for line in lines(cells)):
            errors.append(f"skill level {s['level']} for {s['skill']} means it is gained at level {gained}, but the by-level tables don't give it there")
    slots = collections.Counter((s["choose"], s["level"]) for s in skills if "choose" in s)
    # Standard skills always have a skill level, so none may be left out.
    for name in sorted({"Standard skill"} | {c for c, _ in slots}, key=str.lower):
        for gained in range(1, 9):
            here = slots[(name, 9 - gained)]
            there = sum(choices(cells, name) for cells in levels.get(gained, []))
            if here != there:
                errors.append(f"at_8th has {here} of \"{name}\" at skill level {9 - gained}, but the by-level tables give {there} at level {gained}")
    return errors


def main():
    failed = 0
    for path in sorted(pathlib.Path(sys.argv[1]).glob("*.json")):
        name = path.name.removesuffix(".json").replace("__", "/")
        try:
            errors = check(json.loads(path.read_text(encoding="utf-8")))
        except ValueError as e:
            errors = [str(e)]
        for e in errors:
            print(f"{name}: {e}", file=sys.stderr)
        failed += bool(errors)
    if failed:
        print(f"{failed} class(es) whose at_8th section doesn't match the by-level tables (see scripts/check_at_8th.py)", file=sys.stderr)
        sys.exit(1)


main()
