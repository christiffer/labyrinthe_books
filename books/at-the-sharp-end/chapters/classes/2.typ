#import "/books/lib/components.typ": class-entry

// Each class is a file in data/classes/, rendered in the source's order.
#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

#class("wayfinder")
#class("beggar")
#class("hanot_beggar")
#class("kallah_beggar")
#class("leywalker")
#class("spy")
#class("artificer")
