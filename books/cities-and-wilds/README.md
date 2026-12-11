# Cities and Wilds

The Cities and Wilds (CW) game played between adventures: bases, buildings, capital buildings and city councils, the Wilderness, the Ocean, sieges, troops and ships. Transcribed from `Cities and Wilds/Cities and Wilds.pdf`. The book's layout is described in [`books/README.md`](../README.md).

The prose chapters are `text/<chapter>.md`. The data, each folder in the source's order (`_order.yaml`):

- `data/archetypes/`: the character archetypes (`feature-entry`).
- `data/council_buildings/`, `data/other_capital_buildings/`: the City Council and Non-Governmental Capital Buildings, with their levels (`levelled-entry`).
- `data/buildings/level_<n>/`, `data/buildings/restricted/`: the Base buildings by level, and the Restricted Buildings (`stat-entry`).
- `data/troops/military/`, `data/troops/scouting/`, `data/troops/naval/`: the troops (`stat-entry`).
- `data/ships/`, `data/weaponry/`, `data/spell_cannons/`: the ships and their weapons (`stat-entry`).

The cover (`cover_background: true`: the whole cover page, with the logo and title over the middle of the map, as the source prints it) is page 1's map without its title text: the page's paper texture with the map (an image and its mask) composited over it, rather than the output of `scripts/new-book.sh`.
