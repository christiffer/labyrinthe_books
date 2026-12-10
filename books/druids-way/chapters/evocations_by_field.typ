#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file

= Appendix Two: Evocations by Field

// One (data folder, heading) pair per learning, in the source's order. Each
// folder in data/evocations_by_field/ holds one table per field of that learning.
#let learnings = (
  ("terrain", "Terrain"),
  ("season", "Season"),
  ("aspects", "Aspects"),
)

#for (folder, name) in learnings {
  heading(level: 2)[#name]
  each-file(
    yaml("../data/_files.yaml"),
    "evocations_by_field/" + folder,
    titled-table,
  )
}
