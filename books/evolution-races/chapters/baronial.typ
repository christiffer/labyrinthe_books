#import "/books/lib/components.typ": race-entry
#import "/books/lib/markdown.typ": prose

= Baronial

#prose(read("../text/baronial.md"))

#race-entry(yaml("../data/races/baronial/baronies_humans.yaml"))
#race-entry(yaml("../data/races/baronial/circle_and_hedge.yaml"))

== Blauz, Duidoin and Ggrutuck

#prose(read("../text/blauz_duidoin_ggrutuck.md"))

#race-entry(yaml("../data/races/baronial/blauz.yaml"), heading-level: 3)
#race-entry(yaml("../data/races/baronial/ggrutuck.yaml"), heading-level: 3)
#race-entry(yaml("../data/races/baronial/duidoin.yaml"), heading-level: 3)

== Other Races in the Baronies

#prose(read("../text/baronial_other_races.md"))
