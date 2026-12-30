# Words From Above

The priest rulebook: the priestly classes, their miracles, post-8th tables and statuses. Transcribed from `Words From Above/Words From Above 16.3.pdf`. The book's layout is described in [`books/README.md`](../README.md).

- `data/classes/basic/`, `data/classes/advanced/`: one file per priestly class (`class-entry`), in the order of each `_order.yaml`. A new class goes in one of them.
- `data/innates/`: the table of priests' innate spiritual abilities (`titled-table`).
- `data/miracles/standard/<alignment>/level_<n>/`, `data/miracles/advanced/<alignment>/level_<n>/`: the standard and advanced miracles (`power-entry`), by alignment (`good`, `neutral`, `evil`) and level. `chapters/miracle_list.typ` renders a level once its folder exists.
- `data/miracles/advanced/<section>/`: the advanced miracles that aren't listed by level (`good_or_evil`, `balance`, `shamanic`, `witchcraft_evil`, `witchcraft_goodly`).
- `data/miracles/denomination/<faith>/`: the miracles of each faith (`power-entry`); `chapters/denomination_miracles.typ` lists the faiths. These files are the one copy of every denominational miracle: the Guild Directory and Divine Guidance include them in their churches.
- `data/wayfinders/`: the Wayfinder innates table (`titled-table`) and the Wayfinder miracles (`miracles/`, `power-entry`).
- `data/sphere_types/`: the table of sphere types (`titled-table`).
- `data/post_8th/`: the innate miracles and the miracle trees, then `table_<n>/`, the abilities of each post-8th table (`power-entry`). `chapters/post_8th.typ` lists the tables and their points.
- `data/status/`: the priestly statuses (`status-entry`).
- `data/life_scales/`: the full life scales. The appendix prints their 8th-level life, and Evolution (Classes) all of them (#600).
- `data/spheres/<sphere>/`: the tables of Appendix II, one file per table (`titled-table`); `chapters/spheres.typ` lists the spheres.
