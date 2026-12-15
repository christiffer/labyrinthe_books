#import "/books/lib/markdown.typ": prose, prose-from

// Background only: the rules are superseded by the other rulebooks, which each
// section points at (#46). The background the current books also print is
// theirs, included here (#161, #201): Evolution (Races), En-Garde and The
// Wizards Grimoire. The parts in text/rules/ are this book's own.
#let part(n) = prose(read("../text/rules/" + str(n) + ".md"))
#let races(name) = prose-from(
  "/books/evolution-races/data/races/baronial/" + name + ".yaml",
  field: "background",
)

#part(1)

#races("baronies_humans")

#part(2)

#part(3)

#prose-from("/books/evolution-races/text/baronial_tribal_creatures.md")

#prose-from("/books/evolution-races/text/baronial_magical_creatures.md")

#part(4)

#races("circle_membership")

#part(5)

#races("hedge_wizardry")

#part(6)

#prose-from("/books/evolution-races/text/baronial_daemonkind.md")

#part(7)

#prose-from(
  "/books/evolution-races/text/baronial_daemonkind_flesh_and_blood.md",
)

#part(8)

#prose-from("/books/evolution-races/text/baronial_daemonkind_planar_natives.md")

#part(9)

#races("ggrutuck")

#part(10)

#races("duidoin")

#part(11)

#prose-from("/books/en-garde/data/classes/rovfugr.yaml", field: "background")

#part(12)

#races("blauz")

#part(13)

#prose-from(
  "/books/wizards-grimoire/text/advanced_wizardry_vochstelen_background.md",
)

#part(14)

#prose-from("/books/en-garde/data/classes/valdstayn.yaml", field: "background")

#part(15)
