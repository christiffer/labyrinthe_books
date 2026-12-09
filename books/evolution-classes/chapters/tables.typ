#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data

= Post-8th Abilities for All or Most
// Every table_<n> file in data/tables/, in numeric order.
#for path in data-files(yaml("../data/_files.yaml"), "tables") {
  let t = int(path.match(regex("table_(\d+)\.\w+$")).captures.first())
  heading(level: 2)[Table #t]
  ability-table(load-data(path), t)
}
