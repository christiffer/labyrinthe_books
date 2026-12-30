#import "/books/lib/components.typ": life-scales-at-8th, titled-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../data/_files.yaml")

= Appendix One: Life Scales and Class Variations

#prose(read("../text/appendices_one.md"))

// Every table in data/appendices/life_scales/: its 8th-level life (#600).
#life-scales-at-8th(files, "appendices/life_scales", "Scout Life Scales")

== Racial Modifiers

#prose(read("../text/appendices_racial.md"))

= Appendix Two: Potion Making – Costs and Batches

#each-file(files, "appendices/potion_costs", titled-table)
