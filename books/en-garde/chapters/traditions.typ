#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Warrior Traditions

#prose(read("../text/traditions.md"))

== Tradition Costs and Availability by Class

#prose(read("../text/traditions_costs.md"))

#each-file(yaml("../data/_files.yaml"), "traditions", titled-table)

#prose(read("../text/traditions_list.md"))
