#import "/books/lib/components.typ": guild-entry
#import "/books/lib/data.typ": load-data

= Political Guilds

// One file per guild in data/political/, each on a new page, as the source prints
// them, in the order of the folder's _order.yaml.
#for (i, path) in (
  yaml("../data/_files.yaml").at("political", default: ()).enumerate()
) {
  if i > 0 { pagebreak(weak: true) }
  guild-entry(load-data(path))
}
