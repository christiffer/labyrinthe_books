#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Appendix I: Life Scales and Possible Combinations

// Every table in data/life_scales/.
#each-file(yaml("../data/_files.yaml"), "life_scales", titled-table)

== Racial Commentary

#prose(read("../text/racial_commentary.md"))
