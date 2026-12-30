#import "/books/lib/components.typ": class-entry
#import "/books/lib/markdown.typ": prose

#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

#class("valdstayn")
#class("rovfugr")
// Its short specialist skill table would otherwise split over two pages.
#[
  #show table: it => block(breakable: false, it)
  #class("wind_dancer")
]

== Warrior Sub-Classes Covered Elsewhere

#prose(read("../../text/other_classes.md"))
