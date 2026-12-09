#import "/books/lib/components.typ": ability-table

= Post-8th Abilities for All or Most
#for (t) in array.range(1, 12) {
  heading(level:2)[Table #t]
  ability-table(json("../data/tables/table_" + str(t) + ".json"),t)
}
