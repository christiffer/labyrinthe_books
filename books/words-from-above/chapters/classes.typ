#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": data-files, load-data
#import "/books/lib/markdown.typ": prose

= Basic Priestly Classes

#prose(read("../text/classes.md"))

// Every class in data/classes/basic/, in the order of its _order.yaml, two to a
// page, so that no class is parted from its table.
#for (i, path) in data-files(
  yaml("../data/_files.yaml"),
  "classes/basic",
).enumerate() {
  if i > 0 and calc.even(i) { pagebreak(weak: true) }
  class-entry(load-data(path))
}
