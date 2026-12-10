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
