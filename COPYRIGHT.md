# Copyright and licences

This repository holds two kinds of material, under different terms.

## Rulebook content: all rights reserved

The rules, the text and the artwork of the Labyrinthe rulebooks are © The Labyrinthe Club Ltd. All rights reserved. They are not covered by the GNU GPL. This includes:

- everything in each book's folder, `books/<book>/` (chapters, `text/`, `data/`, `assets/` and `book.yaml`);
- `books/lib/assets/` (the Labyrinthe logo);
- `GLOSSARY.md` (the setting's terms and names);
- the PDFs and web site built from them, and the rules index built from them (`rules-index-<version>.zip`, and the copy in the chat server's image).

You may read them and build the books from this repository for your own use, but don't republish, sell or adapt them without the club's permission.

## Code: GNU GPL v3 or later

Everything else (the build scripts in `scripts/`, the chat server in `chat/`, the Typst template, components and helpers in `books/lib/`, the schemas, `books/site.typ`, the web site's stylesheet and its own pages' text in `books/lib/site/` (e.g. how to connect a chat assistant), CI workflows and tool configuration) is Copyright © 2025–2026 Chris Andrews and contributors, and licensed under the GNU General Public License, version 3 or (at your option) any later version. See [LICENSE](LICENSE).

## Third-party files

- `books/lib/fonts/Alegreya-*.ttf` and `GermaniaOne-Regular.ttf`: the Alegreya and Germania One fonts, under the SIL Open Font License 1.1 (`Alegreya-OFL.txt`, `GermaniaOne-OFL.txt` beside them).
- `books/lib/fonts/Scratching_Tongue.ttf`: the Pict Swirl font, "Freeware fonts by Fuzzypeg". It remains under its author's terms. See [`books/lib/fonts/README.md`](books/lib/fonts/README.md).
- `books/lib/fonts/Spirit_Runes.ttf`, `Mana_Glyphs.ttf`, `Ogham.ttf`, `Ancient.ttf`, `Arcaad.ttf`: the Labyrinthe cipher fonts (Spirit Runes, Mana Glyphs © Eldritch 2004, Beth-Luis-Fearn © 1995 Curtis Clark "free for personal use", and two fonts made from www.flatearth.com fonts). They remain under their authors' terms. See [`books/lib/fonts/README.md`](books/lib/fonts/README.md).
