# Evolution (Classes)

The classes rulebook: multi-classing, pathing, the multi-class options and their costs. The book's layout is described in [`books/README.md`](../README.md).

- `data/multiclass_options/`: one file per class, in the order of its `_order.yaml`. A new class goes here.
- `chapters/standard_classes.typ`: the by-level tables of the standard classes, printed from the class files of their own books: every class with an `at_8th` section (#600), in alphabetical order. There is nothing to add here for a new one.
- `chapters/life_scales.typ`: the full life scales of the specialist books' appendices, printed from those books' own files (#600). A new scale file is added there.
- `data/costs/`: the multi-class cost tables, one per base class.
- `data/tables/`: the numbered ability tables.
- `data/thresholds/post_8th.yaml`: the points needed before each of those tables can be bought from.
