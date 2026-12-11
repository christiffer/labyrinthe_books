#import "/books/lib/components.typ": prose-with-powers
#import "/books/lib/markdown.typ": prose

// One file per faith in text/lesser_faiths/, in the source's order. The
// Guild Directory includes a faith's essentials from its file
// (guild-entry's `faith`).

= Lesser Faiths

#prose(read("../text/lesser_faiths.md"))

#for name in (
  "bhaal",
  "chernobyl",
  "crol_creator",
  "cult_of_iron_and_empire",
  "demar",
  "geldonvol",
  "glass",
  "harlequin",
  "raven",
  "redaip",
  "seanchan",
  "thanatar",
  "the_spiter",
  "zaroan",
  "shamanism",
) {
  prose-with-powers(read("../text/lesser_faiths/" + name + ".md"))
}
