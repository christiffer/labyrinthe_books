#import "/books/lib/components.typ": ability-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": data-files, load-data
#let files = yaml("../../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

= Wizardly Post 8th Abilities

#prose(read("../../text/post_8th_1.md"))

== Table 1 (0pts)

#prose(read("../../text/post_8th_1_table_1.md"))

#abilities(1)

== Table 2 (201pts)

#abilities(2)

== Table 3 (251pts)

#abilities(3)

== Table 4 (276pts)

#abilities(4)
