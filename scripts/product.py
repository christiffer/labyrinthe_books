"""Check the product architecture pages and write their generated parts.

    python3 -I scripts/product.py [--check] <root> <front-matter-dir>

Run it through scripts/product.sh, which extracts each page's front matter as
JSON into <front-matter-dir> (docs/product/a/b.md -> docs__product__a__b.md.json)
and validates it against docs/product/page.schema.json first.

Planned work (see the Milestones page, labyrinthe::architecture::milestones):
a planned feature names its milestone, and a feature that a later milestone
changes lists it in planned_changes and marks the changed rules "*Planned in
<milestone>:*". A feature relies only on features that exist or are planned in
its own or an earlier milestone, unless it lists the later one as a change.

A page is its front matter, then sections headed "## ". The person-written
sections (Overview, User stories, Business rules, and any section not listed
in GENERATED) are kept; everything else is written from the front matter of
every page. With --check nothing is written: stale pages are reported.
"""

import json
import os
import re
import sys

DOCS = "docs/product"
ROOT_FQN = "labyrinthe"
REQUIRED = ["Overview", "User stories", "Business rules"]
GENERATED = ["Uses", "Depends on", "Used by", "Feature tree", "Milestones"]
MILESTONES_FQN = "labyrinthe::architecture::milestones"
NOTICE = (
    "<!-- The front matter and the Overview, User stories and Business rules"
    " sections are written by hand; the rest is generated from the front matter"
    " of every page by scripts/product.sh (devbox run product). -->"
)
STORY = re.compile(r"^- As an? .+, I want .+, so that .+\.$")
RULE = re.compile(r"^(\d+)\. \S")

errors = []


def error(path, message):
    errors.append(f"{path}: {message}")


def fqn_of(path):
    """docs/product/a/b.md -> labyrinthe::a::b; a/README.md -> labyrinthe::a."""
    parts = os.path.relpath(path, DOCS).split(os.sep)
    parts[-1] = parts[-1][: -len(".md")]
    if parts[-1] == "README":
        parts.pop()
    return "::".join([ROOT_FQN] + parts)


def parent_of(fqn):
    return None if fqn == ROOT_FQN else fqn.rsplit("::", 1)[0]


def split(text):
    """(front matter block, {section: body}, [section order])."""
    end = text.find("\n---\n", 3)
    if not text.startswith("---\n") or end < 0:
        raise ValueError("the front matter has no closing ---")
    end += len("\n---\n")
    front, body = text[:end], text[end:]
    sections, order, name = {}, [], None
    for line in body.split("\n"):
        if line.startswith("## "):
            name = line[3:].strip()
            if name in sections:
                raise ValueError(f"two sections headed {name}")
            sections[name] = []
            order.append(name)
        elif name is not None:
            sections[name].append(line)
    return front, {k: "\n".join(v).strip() for k, v in sections.items()}, order


def check_prose(path, sections, order):
    prose = [s for s in order if s in REQUIRED]
    for name in REQUIRED:
        if not sections.get(name):
            error(path, f'no "## {name}" section, or it is empty')
    if prose != [s for s in REQUIRED if s in prose]:
        error(path, "the sections must come in the order " + ", ".join(REQUIRED))
    for line in sections.get("User stories", "").split("\n"):
        if line and not STORY.match(line):
            error(path, f'a user story reads "- As a <who>, I want <what>, so that <why>.": {line}')
    rules = sections.get("Business rules", "")
    if rules and not rules.startswith("None"):
        n = 0
        for line in rules.split("\n"):
            if not line:
                continue
            m = RULE.match(line)
            if not m:
                error(path, f'a business rule is a numbered line ("1. …"), or the section says "None …": {line}')
            elif int(m.group(1)) != n + 1:
                error(path, f"business rule {m.group(1)} should be numbered {n + 1}")
                n = int(m.group(1))
            else:
                n += 1


def main():
    args = sys.argv[1:]
    check = args[:1] == ["--check"]
    if check:
        args = args[1:]
    root, meta_dir = args
    os.chdir(root)

    pages = {}  # fqn -> page
    for dirpath, dirnames, filenames in os.walk(DOCS):
        dirnames.sort()
        for name in sorted(filenames):
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(os.path.join(meta_dir, path.replace("/", "__") + ".json")) as f:
                meta = json.load(f)
            with open(path) as f:
                try:
                    front, sections, order = split(f.read())
                except ValueError as e:
                    error(path, str(e))
                    continue
            fqn = fqn_of(path)
            if meta["fqn"] != fqn:
                error(path, f"fqn is {meta['fqn']}, but its path makes it {fqn}")
            if name != "README.md" and os.path.isdir(path[: -len(".md")]):
                error(path, f"has sub-features in {path[:-3]}/: move it to {path[:-3]}/README.md")
            check_prose(path, sections, order)
            pages[fqn] = dict(meta, fqn=fqn, path=path, front=front, sections=sections, section_order=order)
        if dirpath != DOCS and "README.md" not in filenames:
            error(dirpath, "a folder is a feature with sub-features: it needs a README.md")

    if ROOT_FQN not in pages:
        error(DOCS, "no README.md for labyrinthe")
    for fqn, page in pages.items():
        parent = parent_of(fqn)
        if parent is not None and parent not in pages:
            error(page["path"], f"its parent {parent} has no page")
        for field in ("uses", "depends_on"):
            for other in page[field]:
                if other == fqn:
                    error(page["path"], f"{field} names the feature itself")
                elif other not in pages:
                    error(page["path"], f"{field} names {other}, which has no page")

    # Milestones: what each one delivers, in delivery order.
    milestones = pages.get(MILESTONES_FQN, {}).get("milestones", [])
    title_of = {m["id"]: m["title"] for m in milestones}
    rank = {m["id"]: i for i, m in enumerate(milestones)}
    for fqn, page in pages.items():
        if "milestones" in page and fqn != MILESTONES_FQN:
            error(page["path"], f"only {MILESTONES_FQN} lists the milestones")
        own = page.get("milestone")
        for m in ([own] if own else []) + page.get("planned_changes", []):
            if m not in rank:
                error(page["path"], f"names the milestone {m}, which the Milestones page doesn't list")
        if any(m not in rank for m in ([own] if own else []) + page.get("planned_changes", [])):
            continue
        for m in page.get("planned_changes", []):
            if own and rank[m] <= rank[own]:
                error(page["path"], f"planned_changes names {m}, which isn't later than its own milestone {own}")
        rules = page["sections"].get("Business rules", "")
        for m in page.get("planned_changes", []):
            if f"*Planned in {title_of[m]}:*" not in rules:
                error(page["path"], f'lists {m} in planned_changes, but no business rule is marked "*Planned in {title_of[m]}:*"')
        for title in re.findall(r"\*Planned in ([^:*]+):\*", rules):
            ids = [i for i, t in title_of.items() if t == title]
            if not ids:
                error(page["path"], f"a rule is marked \"Planned in {title}\", which isn't a milestone")
            elif ids[0] not in page.get("planned_changes", []):
                error(page["path"], f"a rule is marked \"Planned in {title}\", but planned_changes doesn't list {ids[0]}")

    def available(page, target):
        """Can page rely on target, given the milestones of both?"""
        m = target.get("milestone")
        if m is None or m not in rank:
            return True
        own = page.get("milestone")
        return (own in rank and rank[m] <= rank[own]) or m in page.get("planned_changes", [])

    for fqn, page in pages.items():
        for field in ("uses", "depends_on"):
            for other in page[field]:
                if other in pages and not available(page, pages[other]):
                    error(page["path"], f"{field} names {other}, planned in {pages[other]['milestone']}, which comes after what this feature belongs to; list that milestone in planned_changes")
        parent = parent_of(fqn)
        if parent in pages and page.get("milestone") and page.get("milestone") != pages[parent].get("milestone") \
                and not available(pages[parent], page):
            error(page["path"], f"is planned in {page['milestone']}, so its parent {parent} must list that milestone in planned_changes")

    # Depends on can't go round in a circle.
    state = {}

    def visit(fqn, trail):
        state[fqn] = "visiting"
        for other in pages[fqn]["depends_on"]:
            if other not in pages:
                continue
            if state.get(other) == "visiting":
                cycle = trail[trail.index(other):] + [other]
                error(pages[fqn]["path"], "depends_on goes round in a circle: " + " -> ".join(cycle))
            elif other not in state:
                visit(other, trail + [other])
        state[fqn] = "done"

    for fqn in pages:
        if fqn not in state:
            visit(fqn, [fqn])

    # Sub-features in the order of the page's `order`, which must name every
    # one, or else alphabetically.
    def children(fqn):
        subs = sorted(o for o in pages if parent_of(o) == fqn)
        order = pages[fqn].get("order")
        if order is None:
            return subs
        names = [s.rsplit("::", 1)[1] for s in subs]
        if sorted(order) != sorted(names):
            missing, unknown = set(names) - set(order), set(order) - set(names)
            error(pages[fqn]["path"], "order must name every sub-feature once"
                  + (f"; missing: {', '.join(sorted(missing))}" if missing else "")
                  + (f"; no such sub-feature: {', '.join(sorted(unknown))}" if unknown else ""))
            return subs
        return [f"{fqn}::{name}" for name in order]

    for fqn in pages:
        children(fqn)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)

    # Tree order: a feature, then its sub-features.
    def walk(fqn):
        yield fqn
        for child in children(fqn):
            yield from walk(child)

    tree_order = list(walk(ROOT_FQN))

    def status(page):
        text = "Existing" if page["status"] == "existing" else f"Planned · {title_of[page['milestone']]}"
        return text + "".join(f" · changes planned in {title_of[m]}" for m in page.get("planned_changes", []))
    used_by = {fqn: [] for fqn in pages}
    for fqn in tree_order:
        for other in pages[fqn]["uses"] + pages[fqn]["depends_on"]:
            if fqn not in used_by[other]:
                used_by[other].append(fqn)

    def rel(frm, to):
        return os.path.relpath(pages[to]["path"], os.path.dirname(pages[frm]["path"]))

    def links(frm, fqns):
        return "\n".join(f"- [`{o}`]({rel(frm, o)}): {pages[o]['title']}"
                         + (f" (planned: {title_of[pages[o]['milestone']]})" if pages[o]["status"] == "planned" else "")
                         for o in fqns) or "None."

    def tree(fqn, depth=0):
        page = pages[fqn]
        line = f"{'  ' * depth}- [{page['title']}]({rel(ROOT_FQN, fqn)}) `{fqn}` ({status(page)})"
        return [line] + [l for c in children(fqn) for l in tree(c, depth + 1)]

    def milestone_section(frm, m):
        adds = [o for o in tree_order if pages[o].get("milestone") == m["id"]]
        changes = [o for o in tree_order if m["id"] in pages[o].get("planned_changes", [])]
        return (f"### {m['title']}\n\n{m['summary']}\n\nAdds:\n\n{links(frm, adds)}\n\nChanges:\n\n"
                + ("\n".join(f"- [`{o}`]({rel(frm, o)}): {pages[o]['title']}" for o in changes) or "None."))

    stale = []
    for fqn in tree_order:
        page = pages[fqn]
        rows = [f"| Status | {status(page)} |"]
        parent = parent_of(fqn)
        if parent is not None:
            rows.append(f"| Parent | [`{parent}`]({rel(fqn, parent)}) |")
        subs = children(fqn)
        if subs:
            rows.append("| Sub-features | " + "<br>".join(f"[`{c}`]({rel(fqn, c)})" for c in subs) + " |")
        out = [page["front"].rstrip("\n"), NOTICE, f"# {page['title']}", f"`{fqn}`", "| | |\n| --- | --- |\n" + "\n".join(rows)]
        for name in REQUIRED:
            out.append(f"## {name}\n\n{page['sections'][name]}")
        out.append(f"## Uses\n\nFeatures it calls or builds on while it runs.\n\n{links(fqn, page['uses'])}")
        out.append(f"## Depends on\n\nFeatures that must be delivered before it can be.\n\n{links(fqn, page['depends_on'])}")
        out.append(f"## Used by\n\nFeatures that use or depend on this one.\n\n{links(fqn, used_by[fqn])}")
        for name in page["section_order"]:
            if name not in REQUIRED and name not in GENERATED:
                out.append(f"## {name}\n\n{page['sections'][name]}")
        if fqn == ROOT_FQN:
            out.append("## Feature tree\n\n" + "\n".join(tree(ROOT_FQN)))
        if fqn == MILESTONES_FQN and milestones:
            out.append("## Milestones\n\nIn delivery order, with the features each one adds and the features it changes.\n\n"
                       + "\n\n".join(milestone_section(fqn, m) for m in milestones))
        text = "\n\n".join(out) + "\n"
        with open(page["path"]) as f:
            current = f.read()
        if current != text:
            stale.append(page["path"])
            if not check:
                with open(page["path"], "w") as f:
                    f.write(text)

    if stale and check:
        print("Out of date (run `devbox run product`):\n  " + "\n  ".join(stale), file=sys.stderr)
        sys.exit(1)
    for path in stale:
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
