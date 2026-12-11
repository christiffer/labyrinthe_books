#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

#let md(name) = prose(read("../../text/post_8th/" + name + ".md"))

== Reincarnation and Rebirth

#md("3")

#titled-table(yaml("../../data/post_8th/3_standard.yaml"))

#md("3_nonstandard")

#titled-table(yaml("../../data/post_8th/3_nonstandard.yaml"))

#md("3_rebirth")

#titled-table(yaml("../../data/post_8th/3_rebirth.yaml"))

#md("3_after")
