# At the Sharp End

The scouts' rulebook (the source's text calls it "The Scout Handbook"): the scout classes, their standard and specialist skills, tendencies, potion making, post-8th abilities and scout statuses. Transcribed from `At the Sharp End/At the Sharp End 16.3.pdf`. The book's layout is described in [`books/README.md`](../README.md).

The chapters that were converted in several parts (`classes`, `skills`, `tendencies`, `potions`, `post_8th`) include one file per part from `chapters/<chapter>/`. Skills and tendencies are prose in `text/`, one heading each.

- `text/at_8th_skills.md`: the note on skill levels under every scout class's 8th-level character (`at_8th`, #600), included by the class files.
- `data/classes/`: the scout classes (`class-entry`), loaded by name from `chapters/classes/`.
- `data/skills/`: the Skill Availabilities by Class tables (`titled-table`, rotated headers).
- `data/tendencies/`: the Tendency Costs and Availability by Class table.
- `data/recipes/<difficulty>/<type>/`: the Simple, Average and Difficult potion recipes, by Healing, General and Poison (`power-entry`). The Immediately Available recipes are prose.
- `data/post_8th/table_<n>/`: the abilities of each post-8th table (`power-entry`).
- `data/status/`: the scout statuses (`status-entry`).
- `data/appendices/life_scales/`: the full life scales. Appendix One prints their 8th-level life, and Evolution (Classes) all of them (#600).
- `data/appendices/potion_costs/`: Appendix Two's tables (`titled-table`).

Each data folder's `_order.yaml` keeps the source's order.
