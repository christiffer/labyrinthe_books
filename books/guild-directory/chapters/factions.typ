#import "/books/lib/components.typ": guild-entry
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose
#import "/books/lib/theme.typ": accent

= Factions

#prose(read("../text/factions.md"))

// The source's "Churches" label over the first entries: a label, not a
// heading, so it doesn't share the Churches chapter's reference target.
#block(above: 1.2em, below: 0.65em, sticky: true, text(
  fill: accent,
  weight: "bold",
)[Churches])

// One file per entry in data/factions/, in the order of its _order.yaml.
// Factions share pages, as the source prints them.
#for path in yaml("../data/_files.yaml").at("factions", default: ()) {
  guild-entry(load-data(path))
}
