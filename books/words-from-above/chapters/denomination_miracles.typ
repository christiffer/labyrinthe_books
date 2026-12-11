#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Miracles by Denomination

#prose(read("../text/denomination_miracles.md"))

// One (data folder, heading) pair per faith, in the source's order. Each folder
// in data/miracles/denomination/ holds that faith's miracles.
#let faiths = (
  ("any", "Any"),
  ("border", "Border"),
  ("bright_lady", "Bright Lady"),
  ("condesecration", "Condesecration"),
  ("cult_of_the_eternal_vampire", "Cult of the Eternal Vampire"),
  ("dark_deliverers", "Dark Deliverers"),
  ("dead_heroes", "Dead Heroes"),
  ("dunatis", "Dunatis"),
  ("empress_goddess", "Empress-Goddess"),
  ("glass", "Glass"),
  ("lady_of_the_stars", "Lady of the Stars"),
  ("mortai", "Mortai"),
  ("sacred_heart", "Sacred Heart"),
  ("st_michael", "St Michael"),
  ("servants_of_evil", "Servants of Evil"),
  ("shaehan", "Shaehan"),
  ("the_tryst", "The Tryst"),
  ("unity", "Unity"),
  ("talthar", "Talthar"),
  ("tsu_ling", "Tsu-Ling"),
  ("the_forge", "The Forge"),
  // Not in the source: shared with the Guild Directory's Lazar (#346).
  ("lazar", "Lazar"),
  // Not in the source: from the Guild Directory, shared with it.
  ("certizal", "Certizal"),
  ("destroyer", "Destroyer"),
  ("iron_and_empire", "Iron and Empire"),
  ("rosarian", "Rosarian Faith"),
  ("soul_forger", "Soul Forger"),
  ("cenric", "Cenric"),
  ("helak", "Helak"),
  ("sorcha", "Sorcha the Dark"),
)

#for (folder, name) in faiths {
  heading(level: 2)[#name]
  each-file(
    yaml("../data/_files.yaml"),
    "miracles/denomination/" + folder,
    power-entry.with(heading-level: 3),
  )
}
