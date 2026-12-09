#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#import "/books/lib/markdown.typ": prose

// The points needed before each table can be bought from, as printed in its
// heading ("Table 1 (0pts)").
#let thresholds = (
  0,
  200,
  250,
  275,
  450,
  600,
  650,
  1000,
  1500,
  3000,
  5250,
  7500,
)

= Post-8th Abilities for All or Most
// Every table_<n> file in data/tables/, in numeric order.
#for path in data-files(yaml("../data/_files.yaml"), "tables") {
  let t = int(path.match(regex("table_(\d+)\.\w+$")).captures.first())
  heading(level: 2)[Table #t (#thresholds.at(t - 1)pts)]
  ability-table(load-data(path), t)
  // The note printed after Table 3.
  if t == 3 { prose(read("../text/table_3_note.md")) }
}
