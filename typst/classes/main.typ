#let title = [
  Evolution (Classes)
]

#set page(
  paper: "a4",
  header: align(right + horizon, title),
  )

#set par(justify: true)
#set text(
  font: "Times New Roman",
  size: 12pt,
)

#align(center, text(17pt)[*#title*])

#show heading: it => [
  #set align(center)
  #set text(13pt, weight: "bold")
  #block(smallcaps(it.body))
]

#show heading.where(level:1): it =>  block(width: 100%)[
  #set align(center)
  #set text(17pt, weight: "bold")
  #block(smallcaps(it.body))
]


= Introduction

With the ever-expanding system it has become necessary to split Evolution into two books. What you have here is the advanced classes book. It contains the famous "All" tables, as well as numerous advanced classes, including the old favourites of Devout Priest or Spiritual Healer, and some new classes such as Mana Vortex and Spiritual Exorcist. It is important to remember that when multi-classing a character retains the restrictions of their base class as well as gaining those of the class they are becoming.

Hopefully the classes included will allow people to shape a character in the way they desire, without feeling they need to have points requests to be on a level playing field.


#include "./tables/tables.typ"

= Multi-Classing Rules

#include("./multiclass.typ")

== Pathing and Multi-Classing between Priest and Wizard

#lorem(100)

== Multiclass Options

#include("./classes/classes.typ")