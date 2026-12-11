#import "/books/lib/components.typ": prose-with-powers

// One file per church in text/churches/, in the source's order. The Guild
// Directory includes a church's essentials from its file (guild-entry's
// `faith`).

= Churches

#for name in (
  "ancestral_summoning",
  "azrai",
  "black_sun",
  "border",
  "cabal",
  "certizal",
  "condesecration",
  "cult_of_the_eternal_vampire",
  "cult_of_the_smith",
  "dark_deliverers",
  "dead_heroes",
  "destroyer",
  "disciples_of_the_bright_lady",
  "dunatis",
  "knowledge",
  "elbereth",
  "empress_goddess",
  "lost_salvation",
  "moradin",
  "mortai",
  "sacred_heart",
  "saint_michael",
  "shaehan",
  "slavik",
  "temple_of_the_rose",
  "the_church_of_cenric",
  "the_church_of_levity",
  "the_forge",
  "the_rings_of_talthar",
  "the_servants_of_evil",
  "the_tryst",
  "tsu_ling",
  "unity",
) {
  // A church's denominational miracle is Words From Above's file, named
  // in the text by a `<!-- power: … -->` line.
  prose-with-powers(read("../text/churches/" + name + ".md"))
}
