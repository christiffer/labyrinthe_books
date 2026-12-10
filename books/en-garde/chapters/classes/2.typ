#import "/books/lib/components.typ": class-entry

#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

#class("duellist")
#class("cavalier")
#class("paladin")
