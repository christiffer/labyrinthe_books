#import "/books/lib/components.typ": life-scales-by-level
#import "/books/lib/markdown.typ": prose

= Life Scales by Level

#prose(read("../text/life_scales.md"))

// The full scales of each specialist book's life scale appendix, from that
// book's own files (shared content, #161, #600). Its appendix prints only the
// 8th-level life. Add a book's new scale here too.

#life-scales-by-level("Warrior Life Scales", "Appendix One: Life Scales", (
  "/books/en-garde/data/life_scales/human.yaml",
  "/books/en-garde/data/life_scales/elven.yaml",
  "/books/en-garde/data/life_scales/miscellaneous.yaml",
))

#life-scales-by-level(
  "Scout Life Scales",
  "Appendix One: Life Scales and Class Variations",
  (
    "/books/at-the-sharp-end/data/appendices/life_scales/human.yaml",
    "/books/at-the-sharp-end/data/appendices/life_scales/non_human.yaml",
  ),
)

#life-scales-by-level("Neuronic Life Scales", "Appendix: Life Scales", (
  "/books/oraculum-insight/data/life_scales/human.yaml",
  "/books/oraculum-insight/data/life_scales/non_human.yaml",
))

#life-scales-by-level(
  "Priest Life Scales",
  "Appendix I: Life Scales and Possible Combinations",
  (
    "/books/words-from-above/data/life_scales/human.yaml",
    "/books/words-from-above/data/life_scales/other_races.yaml",
  ),
)

#life-scales-by-level(
  "Wizard Life Scales",
  "Appendix I: Life Scales and Possible Combinations",
  (
    "/books/wizards-grimoire/data/life_scales/human.yaml",
    "/books/wizards-grimoire/data/life_scales/other_races.yaml",
  ),
)

#life-scales-by-level("Druid Life Scales", "Appendix Four: Life Scales", (
  "/books/druids-way/data/life_scales/human.yaml",
  "/books/druids-way/data/life_scales/non_human.yaml",
))
