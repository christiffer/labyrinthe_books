#import "/books/lib/components.typ": status-costs, status-entry
#import "/books/lib/markdown.typ": prose

#let status(name, ..args) = status-entry(
  yaml("../data/status/" + name + ".yaml"),
  ..args,
)

= Social Status

#prose(read("../text/social_status.md"))

#status("imperial_noble")
#status("yeoman")

== Baronial Ritters

#prose(read("../text/baronial_ritters.md"))

#status("ritter_ghrayve", heading-level: 3)
#status("ritter_drachyul", heading-level: 3)

== Ishmaic Status (Djinn)

#prose(read("../text/ishmaic_status.md"))

#for pasha in (
  "fire",
  "water",
  "air",
  "earth",
  "twilight",
  "light",
  "darkness",
) {
  status("pasha_of_" + pasha, heading-level: 3)
}
#status-costs(yaml("../data/status_costs/ishmaic.yaml"))

== Amles Status

#prose(read("../text/amles_status.md"))

#for name in ("amles_fortune", "oni", "honoured_one", "dishonoured_one") {
  status(name, heading-level: 3)
}
#status-costs(yaml("../data/status_costs/amles.yaml"))
