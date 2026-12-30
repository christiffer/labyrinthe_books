#import "/books/lib/components.typ": class-entry
#import "/books/lib/markdown.typ": prose

#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

#class("valdstayn")
#class("rovfuger")
#class("wind_dancer")

== Warrior Sub-Classes Covered Elsewhere

#prose(read("../../text/other_classes.md"))
