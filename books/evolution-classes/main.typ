#import "/books/lib/book.typ": book, book-index

#show: book.with(
  title: [Evolution (Classes)],
  cover: image("assets/cover.jpeg"),
)

#include "chapters/intro.typ"
#pagebreak()
#include "chapters/tables.typ"

#pagebreak()
#include "chapters/multiclass.typ"

#pagebreak()
#include "chapters/pathing.typ"

#pagebreak()
#include "chapters/multiclass_options.typ"

#pagebreak()
#include "chapters/costs.typ"

#pagebreak()
#book-index()

#pagebreak()
#include "chapters/acknowledgement.typ"
