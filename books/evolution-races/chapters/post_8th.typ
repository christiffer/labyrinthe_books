#import "/books/lib/components.typ": race-table
#import "/books/lib/data.typ": data-files, load-data
#import "/books/lib/markdown.typ": prose

#let tables = data-files(yaml("../data/_files.yaml"), "tables")

// The tables in data/tables/ whose file name starts with `group`, in numeric order.
#let group-tables(group) = {
  tables
    .filter(path => path.split("/").last().starts-with(group + "_table_"))
    .map(path => race-table(load-data(path), heading-level: 3))
    .join()
}

= Post-8th Abilities

#prose(read("../text/post_8th.md"))

== Tribal Post 8th Abilities
#group-tables("tribal")

== Spiritless Post 8th Abilities

#prose(read("../text/spiritless.md"))

#group-tables("spiritless")

== Ishmaic Post 8th Tables
#group-tables("ishmaic")

== Baronial Post 8th Abilities
#group-tables("baronial")

== Amlesian (previously Oriental) Post 8th Abilities
#group-tables("amlesian")

== Other Races Post 8th Tables
#group-tables("other")
