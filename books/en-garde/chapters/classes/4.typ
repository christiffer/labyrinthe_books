#import "/books/lib/components.typ": class-entry

#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

// Each class starts on a new page, as in the source.
#for name in ("budoka", "power_master", "power_warrior", "kensai") {
  pagebreak(weak: true)
  class(name)
}
