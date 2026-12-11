#import "/books/lib/components.typ": feature-entry
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose

= Places from the Almanacs

#prose(read("../text/almanac-places.md"))

// Every file in data/places/, one per place (feature.schema.json), in
// file-name order. The folder may be empty: it is absent from _files.yaml
// until then (and _files.yaml empty, which loads as none).
#let files = yaml("../data/_files.yaml")
#for path in if files == none { () } else {
  files.at("places", default: ())
} {
  feature-entry(load-data(path))
}
