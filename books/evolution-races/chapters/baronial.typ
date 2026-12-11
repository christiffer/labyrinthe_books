#import "/books/lib/components.typ": race-entry
#import "/books/lib/markdown.typ": prose

// The background of the races, the Circle and Hedge Wizardry is in its own
// files and `background` fields, which Dominion of the Circle also prints
// (#161, #201).
#let part(name) = prose(read("../text/" + name + ".md"))
#let baronial(name, ..args) = race-entry(
  yaml("../data/races/baronial/" + name + ".yaml"),
  ..args,
)

= Baronial

#prose(read("../text/baronial.md"))

#baronial("baronies_humans")
#baronial("circle_and_hedge")
#baronial("circle_membership", heading-level: 3)
#baronial("hedge_wizardry", heading-level: 3)
#baronial("talthar", heading-level: 3)

== Blauz, Duidoin and Ggrutuck

#part("baronial_daemonkind")
#part("blauz_duidoin_ggrutuck")
#part("baronial_daemonkind_flesh_and_blood")
#part("blauz_duidoin_ggrutuck_2")
#part("baronial_daemonkind_planar_natives")

#baronial("blauz", heading-level: 3)
#baronial("ggrutuck", heading-level: 3)
#baronial("duidoin", heading-level: 3)

== Other Races in the Baronies

#part("baronial_other_races")
#part("baronial_tribal_creatures")
#part("baronial_other_races_2")
#part("baronial_magical_creatures")
