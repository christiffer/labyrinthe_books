# Fonts the books ship

`scripts/build.sh` adds this folder to Typst's font path, and the web site
serves the theme's fonts from it (`web-fonts` in `../theme.typ`), as WOFF2
copies `scripts/site.sh` makes.

The theme's fonts (#93), both under the SIL Open Font License 1.1 (the
licence texts are beside them):

- `Alegreya-Regular.ttf`, `-Italic`, `-Bold`, `-BoldItalic`: Alegreya 2.008
  by Juan Pablo del Peral (Huerta Tipográfica), the text face of the Cities
  and Wilds rulebook. `Alegreya-OFL.txt`. Its small capitals are the font's
  own (`smallcaps`).
- `GermaniaOne-Regular.ttf`: Germania One by John Vargas Beltrán, for chapter
  and entry titles (`display()` in `../theme.typ`). Cities and Wilds uses CC
  Prince of Darkness, a commercial Comicraft font we can't ship; Germania One
  is the nearest free face. `GermaniaOne-OFL.txt`; "Germania" is a Reserved
  Font Name, so a modified copy must be renamed.

The cipher fonts:

- `Scratching_Tongue.ttf`: Pict Swirl (family name "Theban" in Typst), the
  Calabrim 'Scratching Tongue' cipher in the Races book, rendered by
  `cipher-table("Theban")`. "Freeware fonts by Fuzzypeg" (from the font's name
  table). The source rulebook names it Pictswirl.
- `Spirit_Runes.ttf`: Spirit Runes, the runes in *Words From Above*, rendered
  by `cipher-table("Spirit Runes")` and `cipher-row`. It records no author or
  licence. Repaired with fontTools so Typst loads it: its OS/2 table was
  version 0 (now 4), it had no PostScript name, and its Mac name records said
  "Spirit Runes - Blocked" (now "Spirit Runes", as the Windows ones say).

The four below are the other scripts of *At the Sharp End*'s Appendix Three:
Languages, rendered by `cipher-table`. Each was repaired with fontTools so
Typst loads it, as Spirit Runes was: OS/2 table raised to version 4, and a
PostScript name and plain family name added.

- `Mana_Glyphs.ttf`: Mana Glyphs (handwritten style), "Mana Glyphs © Eldritch
  2004. All Rights Reserved" (name table; it was "Craig's Mana Glyphs"). The
  letters are typed lowercase (`cipher-table("Mana Glyphs", lowercase: true)`);
  uppercase T is TH and A, E, I are the vowel dots. It has no Q or X: the
  source spells them KW and KS.
- `Ogham.ttf`: Beth-Luis-Fearn, "© 1995 by Curtis Clark, free for personal
  use". It has no J, K, V, W or X; the source prints those as Latin letters
  (`plain: "JKVWX"`). *The Druids Way*'s Appendix Three uses it too, leaving
  those letters blank as its source does (`blank: "JKVWX"`).
- `Ancient.ttf`: "Labyrinthe Ancient", made from Ch`Launo from
  www.flatearth.com (the name table records no licence).
- `Arcaad.ttf`: "Labyrinthe Arcaad", made from En'Dankai from
  www.flatearth.com (the name table records no licence).

The covers' fonts:

- `UncialAntiqua-Regular.ttf`: Uncial Antiqua by Brian J. Bonislawsky
  (Astigmatic), under the SIL Open Font License 1.1 (`UncialAntiqua-OFL.txt`;
  "Uncial Antiqua" is a Reserved Font Name). The Celtic display face of the
  typeset cover of The Land of the Seven Winds
  (`books/land-of-the-seven-winds/assets/cover.typ`), rendered to an SVG, so
  the build itself doesn't need it.
