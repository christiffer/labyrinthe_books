#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Appendices

== Appendix I: Life Scales and Possible Combinations

// Every table in data/life_scales/.
#each-file(yaml("../data/_files.yaml"), "life_scales", titled-table)

#prose(read("../text/appendices_life_scales.md"))

== Appendix II: Multi Classing Warlock

#prose(read("../text/appendices_warlock.md"))

#titled-table(yaml("../data/appendices/warlock_races.yaml"))

#prose(read("../text/appendices_warlock_2.md"))
