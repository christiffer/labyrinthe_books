# Basic Handbook

The club's handbook for new players: the game system, the basic classes with their spells and miracles, the basic races, the background, post-8th development and the appendices. Transcribed from `Handbook/handbook_labyrinthe_3_5.pdf`. The book's layout is described in [`books/README.md`](../README.md).

Each chapter with several parts includes `chapters/<chapter>/<n>.typ`, one per conversion chunk (#50), and their prose is in `text/<chapter>/`.

- `data/game_system_1/`, `data/game_system_2/`: the game system's tables (`titled-table`).
- `data/classes_1/`, `classes_2/`, `classes_3/`, `classes_7/`: the basic classes' life and skills tables (`titled-table`), for the warrior, scout, wizard and priest brackets.
- `data/spells/<colour>/`: the wizard spells of each colour (`power-entry`), in the order of each folder's `_order.yaml`.
- `data/miracles/<level>/`: the priestly miracles of each level (`power-entry`), in the order of each folder's `_order.yaml`.
- `data/races_1/`, `data/races_2/`: the races' level and ability tables (`titled-table`).
- `data/post_8th/`: the post-8th tables, `1_*` and `2_*` for the two parts of the chapter (`ability-table`, and `titled-table` for the thresholds and miracle trees).
- `data/life_points/`: Appendix III's life point tables (`titled-table`).
- `data/appendices_3/`: the scroll cost and life cap tables and the Draves' tables (`titled-table`).
