// Preview only: deliberately outside books/ and its release catalogue.
#import "/books/lib/book.typ": book, book-index
#import "/books/lib/components.typ": ability-table, titled-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/refs.typ": book-chapter
#import "/books/lib/theme.typ": accent, display

#let review = json("/build/review/data.json")
#show: book.with(
  title: "New Rules - Draft (Unapproved)",
  version: "Draft " + review.edition,
  date: review.date,
  cover: align(center + horizon)[
    #text(26pt, display[Proposed Rules])
    #v(1em)
    #text(15pt, fill: accent, weight: "bold")[Not current game rules]
    #linebreak()
    For review and Labyrinthe Club sign-off
  ],
)

#book-chapter("new-rules", chapter: "review", {
  let first = true
  for row in review.blocks {
    if row.kind == "heading" {
      if row.level == 1 {
        if not first and row.title in ("Core", "Class books", "Guilds and faiths") {
          pagebreak(weak: true)
        }
        first = false
      }
      heading(level: row.level, row.title)
    } else if row.kind == "prose" {
      prose(row.text)
    } else if row.kind == "abilities" {
      block(breakable: false, ability-table(row.rows, row.table))
    } else if row.kind == "table" {
      titled-table(row.data)
    } else {
      panic("Unknown review block: " + row.kind)
    }
  }
  pagebreak()
  book-index()
})
