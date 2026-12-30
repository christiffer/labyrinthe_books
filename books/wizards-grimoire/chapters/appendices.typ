#import "/books/lib/components.typ": life-scales-at-8th, titled-table
#import "/books/lib/markdown.typ": prose

= Appendices

== Appendix I: Life Scales and Possible Combinations

// Every table in data/life_scales/: its 8th-level life (#600).
#life-scales-at-8th(
  yaml("../data/_files.yaml"),
  "life_scales",
  "Wizard Life Scales",
)

== Appendix II: Multi Classing Warlock

#prose(read("../text/appendices_warlock.md"))

#titled-table(yaml("../data/appendices/warlock_races.yaml"))

#prose(read("../text/appendices_warlock_2.md"))
