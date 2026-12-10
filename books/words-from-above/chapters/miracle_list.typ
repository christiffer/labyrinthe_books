// Shared by the miracle chapters (not a chapter itself).
#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

#let files = yaml("../data/_files.yaml")

// One alignment's miracles: a "<name> Miracles" heading, then for each level
// that has a folder data/miracles/<kind>/<alignment>/level_<n>/, an
// "<n>th Level <name> <label>" heading (label "Miracles" or "Advanced
// Miracles", as printed) and every miracle in that folder, in the order of its
// _order.yaml. A level with no folder is skipped.
// `intro` is the prose printed under the alignment's heading, if any.
#let miracles(kind, alignment, name, label: "Miracles", intro: none) = {
  let folder(level) = (
    "miracles/" + kind + "/" + alignment + "/level_" + str(level)
  )
  let levels = range(1, 11).filter(level => folder(level) in files)
  if levels.len() > 0 {
    heading(level: 2)[#name Miracles]
    intro
  }
  for level in levels {
    let suffix = ("st", "nd", "rd").at(level - 1, default: "th")
    heading(level: 3)[#level#suffix Level #name #label]
    each-file(files, folder(level), power-entry.with(heading-level: 4))
  }
}
