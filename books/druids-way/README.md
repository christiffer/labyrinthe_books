# The Druids Way

The druid rulebook: the druidic classes, their evocations, talismans, post-8th tables and statuses. Transcribed from `Druid/Druid 16.3.pdf`. The book's layout is described in [`books/README.md`](../README.md).

- `data/classes/`: the druidic classes (`class-entry`), each with its 8th-level character and by-level tables; `chapters/intro.typ` adds its armour rules from `text/intro_<class>_armour.md`.
- `data/evocation_lists/`: the Standard Evocation List (`titled-table`).
- `data/evocations/standard/`: the standard evocations (`power-entry`), in the order of its `_order.yaml`.
- `data/evocations/advanced/part_<n>/`: the advanced evocations (`power-entry`), in source order across the parts; `chapters/advanced_evocations/<n>.typ` renders each part.
- `data/evocation_fields/`: the table of every evocation and its fields (`titled-table`).
- `data/talismans/`: the druidic talismans (`power-entry`).
- `data/post_8th/table_<n>/`: the abilities of each post-8th table (`power-entry`); `chapters/post_8th/<n>.typ` lists the tables and their points.
- `data/status/`: the druidic statuses (`status-entry`).
- `data/conclaves/`: each sample conclave's evocation list (`titled-table`); its prose is in `text/conclaves/`.
- `data/evocations_by_field/<learning>/`: Appendix Two, one table per field (`titled-table`).
- `data/life_scales/`: the appendix's life scale tables (`titled-table`).
