// The cover: the source's title page (its title and subtitle) set in type,
// as the source has no cover art. Rendered to cover.svg by
// `scripts/typeset-cover.sh divine-guidance`.
//
// The source sets its title in Helvetica Bold and its subtitle in a serif;
// Liberation Sans Bold and Alegreya (books/lib/fonts/) stand in for them.

#set page(width: 13cm, height: auto, margin: 0.8cm, fill: none)
#set align(center)
#set par(leading: 0.55em, spacing: 0em)

#text(font: "Liberation Sans", weight: "bold", size: 44pt)[
  Divine\
  Guidance
]

#v(1cm)
#text(font: "Alegreya", size: 12pt)[
  #set par(leading: 0.7em)
  Being a source book and guide to the Faiths and Religions within the Empire
  and a treatise into the nature of Supernatural Power within and around Primus
]
