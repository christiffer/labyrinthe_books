#import "/books/lib/components.typ": race-entry
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose

= Regional Races and Variants

#prose(read("../text/regional.md"))

// Every file in data/races/regional/, one per place or people, in file-name
// order. The folder may be empty: it is absent from _files.yaml until then.
#for path in yaml("../data/_files.yaml").at("races/regional", default: ()) {
  race-entry(load-data(path))
}

== The Races of Carador and the Serpent Isle

#for path in yaml("../data/_files.yaml").at("races/regional/carador") {
  race-entry(load-data(path), heading-level: 3)
}
