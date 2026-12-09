#import "/books/lib/book.typ": book, book-index

#show: book.with(
  title: [Evolution (Races)],
  cover: image("../lib/assets/labyrinthe.jpeg"), // TODO: Add proper races cover image
)

#include "chapters/intro.typ"
#pagebreak()

#include "chapters/standard_races.typ"

#pagebreak()
#include "chapters/tribals.typ"

#pagebreak()
#include "chapters/children_of_magic.typ"

#pagebreak()
#include "chapters/ishmaic.typ"

#pagebreak()
#include "chapters/baronial.typ"

#pagebreak()
#include "chapters/amles.typ"

#pagebreak()
#include "chapters/social_status.typ"

#pagebreak()
#include "chapters/post_8th.typ"

#pagebreak()
#include "chapters/multi_races.typ"

#pagebreak()
#book-index()

#pagebreak()
#include "chapters/acknowledgement.typ"
