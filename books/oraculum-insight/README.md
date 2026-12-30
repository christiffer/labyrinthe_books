# Oraculum Insight

The neuronics rulebook: the neuronic classes, their abilities, post-8th tables and statuses. Transcribed from `O-Insight/O-Insight 16.3.pdf`. The book's layout is described in [`books/README.md`](../README.md).

- `data/classes/`: one file per neuronic class (`class-entry`), in the order of its `_order.yaml`. A new class goes here.
- `data/abilities/standard/`, `data/abilities/specialist/`: the standard and specialist neuronic abilities (`power-entry`), in the order of each `_order.yaml`.
- `data/post_8th/table_<n>/`: the abilities of each post-8th table (`power-entry`).
- `data/status/`: the neuronic statuses (`status-entry`).
- `data/life_scales/`: the full life scales. The appendix prints their 8th-level life, and Evolution (Classes) all of them (#600).
