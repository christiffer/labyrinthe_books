#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

#let md(name) = prose(read("../../text/post_8th/" + name + ".md"))

#md("1")

#titled-table(yaml("../../data/post_8th/1_thresholds.yaml"))

#md("1_after_thresholds")
