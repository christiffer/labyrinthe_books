#import "/books/lib/components.typ": class-entry
#import "/books/lib/markdown.typ": prose

#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

#pagebreak(weak: true)
#class("valdstayn")
#pagebreak()
#class("rovfuger")
#pagebreak()
#class("wind_dancer")
#pagebreak()

== Warrior Sub-Classes Covered Elsewhere

#prose(read("../../text/other_classes.md"))
