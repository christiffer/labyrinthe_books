#import "/books/lib/components.typ": feature-entry
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose

= Local Faiths

#prose(read("../text/local_faiths.md"))

// Every file in data/faiths/, one faith per file (feature.schema.json), in
// file-name order. The folder may be empty: it is then absent from
// _files.yaml.
#for path in yaml("../data/_files.yaml").at("faiths", default: ()) {
  feature-entry(load-data(path))
}
