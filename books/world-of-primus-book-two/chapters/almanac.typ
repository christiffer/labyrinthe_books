#import "/books/lib/components.typ": feature-entry
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose

= From the Almanacs

#prose(read("../text/almanac.md"))

// Every file in data/almanac/, one place, people or event per file (feature.schema.json), in
// file-name order. The folder may be empty: it is absent from _files.yaml
// until then (and _files.yaml empty, which loads as none).
#let files = yaml("../data/_files.yaml")
#for path in if files == none { () } else {
  files.at("almanac", default: ())
} {
  feature-entry(load-data(path))
}
