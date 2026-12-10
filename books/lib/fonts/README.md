# Fonts the books ship

`scripts/build.sh` adds this folder to Typst's font path.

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
