# En-Garde

The warrior rulebook (The Warrior Handbook): the warrior classes, specialist skills, traditions, post-8th tables and statuses. Transcribed from `Enguard/Enguard 16.3.1.pdf`. The book's layout is described in [`books/README.md`](../README.md).

- `data/classes/`: one file per warrior class (`class-entry`). `chapters/classes/<n>.typ` render them in the source's order (one part per conversion chunk).
- `data/skills/`: the Skill Availabilities by Class table (`titled-table`). The skills themselves are prose, in `text/skills.md`. Weapon Mastery, Enhanced Reflexes and +6/2 Stamina are in `text/skills/`, which The Druids Way, The Wizards Grimoire and At the Sharp End include too (shared content).
- `data/traditions/`: the Tradition Costs and Availability by Class table (`titled-table`). The traditions are prose, in `text/traditions*.md`.
- `data/post_8th/table_<n>/`: the abilities of each post-8th table (`power-entry`), in the order of each `_order.yaml`. The source has no Table 6. `chapters/post_8th/<n>.typ` give each table's heading and points.
- `data/status/`: the warrior statuses (`status-entry`).
- `data/life_scales/`: the full life scales. Appendix One prints their 8th-level life, and Evolution (Classes) all of them (#600). Appendix Two (Life Caps) includes the Basic Handbook's Life Capping text and table, and Appendix Three its Damage Reductions and Resistance Levels (#161).
