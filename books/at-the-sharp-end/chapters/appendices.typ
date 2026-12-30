#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../data/_files.yaml")

= Appendix One: Life Scales and Class Variations

#prose(read("../text/appendices_one.md"))

#each-file(files, "appendices/life_scales", titled-table)

== Racial Modifiers

#prose(read("../text/appendices_racial.md"))

= Appendix Two: Potion Making – Costs and Batches

#each-file(files, "appendices/potion_costs", titled-table)
