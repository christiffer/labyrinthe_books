#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

#let files = yaml("../data/_files.yaml")

// The source numbers a miracle's lists 1), 2) …, and the lists inside them a), b) ….
#set enum(numbering: "1)a)")

// One alignment's miracles: a "<name> Miracles" heading, then for each level
// that has a folder data/miracles/standard/<alignment>/level_<n>/, an
// "<n>th Level <name> Miracles" heading and every miracle in that folder, in
// the order of its _order.yaml. A level with no folder is skipped.
#let miracles(alignment, name) = {
  heading(level: 2)[#name Miracles]
  for level in range(1, 11) {
    let folder = "miracles/standard/" + alignment + "/level_" + str(level)
    if folder in files {
      let suffix = ("st", "nd", "rd").at(level - 1, default: "th")
      heading(level: 3)[#level#suffix Level #name Miracles]
      each-file(files, folder, power-entry.with(heading-level: 4))
    }
  }
}

= Standard Miracles

#miracles("good", "Goodly")
