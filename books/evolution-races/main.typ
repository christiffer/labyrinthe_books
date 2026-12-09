#import "/books/lib/book.typ": book, book-index

#show: book.with(
  title: [Evolution (Races)],
  cover: image("../lib/assets/labyrinthe.jpeg"), // TODO: Add proper races cover image
)

#include "chapters/intro.typ"
#pagebreak()

#book-index()

#pagebreak()
#include "chapters/standard_races.typ"

#pagebreak()
#include "chapters/acknowledgement.typ"
