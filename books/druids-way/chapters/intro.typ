#import "/books/lib/components.typ": class-entry
#import "/books/lib/markdown.typ": prose

// Each class is its class file (data/classes/), with its armour rules and
// specialist skills (text/intro_*_armour.md) passed as the entry's body.
#let md(name) = prose(read("../text/" + name + ".md"))
#let class(name) = class-entry(
  yaml("../data/classes/" + name + ".yaml"),
  body: md("intro_" + name + "_armour"),
)

= Introduction

#md("intro")

#class("druid")

#class("high_druid")

#class("forest_guardian")
