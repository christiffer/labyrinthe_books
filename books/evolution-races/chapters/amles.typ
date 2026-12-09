#import "/books/lib/components.typ": race-entry
#import "/books/lib/markdown.typ": prose

= The People of Amles (Previously Orientals)

#prose(read("../text/amles.md"))

#race-entry(yaml("../data/races/amlesian/amlesian_humans.yaml"))

== Other Races

#prose(read("../text/amles_other_races.md"))

#for name in (
  "faeries",
  "goblins",
  "trolls",
  "amlesian_ogres",
  "amlesian_barbarians",
  "amlesian_ratfolk",
  "amlesian_samila",
) {
  race-entry(yaml("../data/races/amlesian/" + name + ".yaml"), heading-level: 3)
}
