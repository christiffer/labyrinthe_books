#import "/books/lib/components.typ": class-entry

// Each class is a file in data/classes/, rendered in the source's order.
#let class(name) = class-entry(yaml("../../data/classes/" + name + ".yaml"))

= Classes

#class("warrior")
// Placeholder: Ranger, Archer and Monk are written by their conversion chunk (#48).
