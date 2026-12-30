# The Wizards Grimoire

The mana users' rulebook: the wizard classes, their spells, the new colours of magic, post-8th abilities, the Advanced Grimoire and wizardly statuses. Transcribed from `Wizard Grimoire/Wizard Grimoire 16.3.pdf`. The book's layout is described in [`books/README.md`](../README.md).

The chapters that were converted in several parts (`elemental_spells`, `new_colours`, `post_8th`, `advanced_grimoire`) include one file per part from `chapters/<chapter>/`.

- `data/classes/`: the Wizard class (`class-entry`) and the Introduction's other tables (Warlock levels, magic colours, casting damage, stackable glyphs, opposites), loaded by name.
- `data/advanced_classes/`: the Advanced Wizardry subclass tables (`titled-table`), loaded by name.
- `data/spells/<colour>/`: the standard spells of each colour, elemental and new (`power-entry`). A new spell goes here.
- `data/new_colours/`: the New Colours of Magic tables (colour alignments, drakes).
- `data/post_8th/table_<n>/`: the abilities of each post-8th table (`power-entry`).
- `data/grimoire/<colour>/`: the Advanced Grimoire spells of each colour, Witch Doctor and Sorcery (`power-entry`).
- `data/status/`: the wizardly statuses (`status-entry`).
- `data/manufacturing/`: the scroll costs table.
- `data/life_scales/`: the full life scales. Appendix I prints their 8th-level life, and Evolution (Classes) all of them (#600).
- `data/appendices/`: Appendix II's table (`titled-table`).
- `assets/mana_glyphs/`: the mana glyph table and glyphs, as images from the source.

Each data folder's `_order.yaml` keeps the source's order.
