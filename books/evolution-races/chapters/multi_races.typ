#import "/books/lib/components.typ": cost-table, race-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

#let files = yaml("../data/_files.yaml")

= Multi-Race Rules

#prose(read("../text/multi_race_rules.md"))

#pagebreak()
= Multi-Race Options

// Every multi-race in data/multi_races/, alphabetically. To add one, add a file there.
#each-file(files, "multi_races", race-entry)

#pagebreak()
= Multi-Race-Tables of Costs

#prose(read("../text/multi_race_costs.md"))

// Every table in data/multi_race_costs/, in the order of its _order.yaml.
#each-file(files, "multi_race_costs", cost-table)
