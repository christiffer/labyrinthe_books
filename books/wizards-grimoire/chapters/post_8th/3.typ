#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")
#let paths(n) = data-files(files, "post_8th/table_" + str(n))
#let abilities(n) = ability-table(paths(n).map(load-data), n)

== Table 9 (1,500pts)

#abilities(9)

== Table 10 (3,000pts)

// The note printed before Shadow Play applies to it and the abilities after
// it, so it splits the table there.
#let table-10 = paths(10)
#let split = table-10.position(path => path.ends-with("/shadow_play.yaml"))
#ability-table(table-10.slice(0, split).map(load-data), 10)
#prose(read("../../text/post_8th_3_table_10.md"))
#ability-table(table-10.slice(split).map(load-data), 10)

== Table 11 (5,250pts)

#abilities(11)

== Table 12 (7,500pts)

#abilities(12)
