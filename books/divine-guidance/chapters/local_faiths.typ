#import "/books/lib/components.typ": feature-entry, prose-with-powers
#import "/books/lib/data.typ": load-data
#import "/books/lib/markdown.typ": prose

= Local Faiths

#prose(read("../text/local_faiths.md"))

// Every file in data/faiths/, one faith per file (feature.schema.json), in
// file-name order. The folder may be empty: it is then absent from
// _files.yaml.
// Gods of a faith in text/local_faiths/, one file each, after the faith's own
// text. The Guild Directory includes a god from its file (guild-entry's
// `faith`), and the file includes its denominational miracle from Words From
// Above.
#let gods = (
  torsland_dales_local_gods: ("sorcha", "lazar", "helak_the_herald_of_the_sun"),
)

#for path in yaml("../data/_files.yaml").at("faiths", default: ()) {
  feature-entry(load-data(path))
  let name = path.split("/").last().trim(".yaml", at: end)
  for god in gods.at(name, default: ()) {
    prose-with-powers(read("../text/local_faiths/" + god + ".md"))
  }
}
