#import  "../functions.typ": json_to_table

= Post-8th Abilities for All or Most
#for (t) in array.range(1, 12) {
  heading(level:2)[Table #t]
  json_to_table(json("./tables/table_" + str(t) + ".json"),t)
}
