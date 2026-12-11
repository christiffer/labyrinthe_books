#import "/books/lib/markdown.typ": prose
#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file

#let files = yaml("../data/_files.yaml")

= Appendix One: Life Scales

Below you will find the life scale tables for the various race/class combination.

If the life scale for a particular race is not listed then that combination is not standardly permissible.

// Every table in data/life_scales/, in the order of its _order.yaml.
#each-file(files, "life_scales", titled-table)

#pagebreak()

= Appendix Two: Life Caps

// Shared with the Basic Handbook, which owns the rule (#161).
#prose(read("/books/basic-handbook/text/appendices/3_life_capping_1.md"))

#titled-table(yaml("/books/basic-handbook/data/appendices_3/life_cap.yaml"))

#prose(read("/books/basic-handbook/text/appendices/3_life_capping_2.md"))
