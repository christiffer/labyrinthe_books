#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

= The Advanced Grimoire

#prose(read("../../text/advanced_grimoire_1.md"))

#align(center)[
  Ele: Basic colours of Grey, Red, Blue, Green, Brown, Black and White.

  NC: New Colours of Magic – Gold, Silver, Bronze, Jade, Onyx, Ebony and Ivory.
]

#grid(
  columns: 6,
  column-gutter: 1em,
  row-gutter: 0.6em,
  [*Bk*: Black],
  [*Bl*: Blue],
  [*Br*: Brown],
  [*Bz*: Bronze],
  [*Eb*: Ebony],
  [*Gl*: Gold],

  [*Gn*: Green],
  [*Gr*: Grey],
  [*Iv*: Ivory],
  [*R*: Red],
  [*Si*: Silver],
  [*W*: White],

  [*J*: Jade], [*O*: Onyx], [*Soc*: Sorcery],
)

== General Magic

#prose(read("../../text/advanced_grimoire_1_general.md"))

#each-file(files, "grimoire/general", power-entry.with(heading-level: 3))

=== Any Published Colour

#prose(read("../../text/advanced_grimoire_1_any_colour.md"))

#each-file(files, "grimoire/any_colour", power-entry.with(heading-level: 4))

== Black Magic

#each-file(files, "grimoire/black", power-entry.with(heading-level: 3))

== Blue Magic

#each-file(files, "grimoire/blue", power-entry.with(heading-level: 3))
