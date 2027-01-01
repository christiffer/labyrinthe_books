// Preview only: deliberately outside books/ and its release catalogue.
#import "/books/lib/book.typ": book, book-index
#import "/books/lib/components.typ": ability-table, power-row, titled-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/refs.typ": book-chapter
#import "/books/lib/theme.typ": accent, display, header-fill

// Only use the extra Table column for tables mixing multiple purchase tiers.
#let review-ability-table(rows, title) = {
  if not rows.any(row => "table" in row) {
    ability-table(rows, title)
  } else {
    table(
      columns: (19%, 44%, 16%, 9%, 12%),
      fill: header-fill,
      table.header(
        repeat: true,
        ..("Title", "Description", "Available To", "Table", "Cost").map(
          c => align(center + horizon, strong(c)),
        ),
      ),
      ..rows
        .map(row => {
          let cells = power-row(row, title)
          // Draft rows are scalar: exactly title, description, availability, cost.
          assert(cells.len() == 4)
          (
            ..cells.slice(0, 3),
            align(center, row.at("table", default: "—")),
            cells.at(3),
          )
        })
        .flatten(),
    )
  }
}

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
        if not first and row.title in ("Core", "Class books") {
          pagebreak(weak: true)
        }
        first = false
      }
      heading(level: row.level, row.title)
    } else if row.kind == "prose" {
      prose(row.text)
    } else if row.kind == "cover-proof" {
      pagebreak(weak: true)
      block(breakable: false, [
        #align(center, text(11pt, weight: "bold", row.caption))
        #v(0.5em)
        #align(center, image("/docs/proposed-rules/assets/" + row.file, width: 100%))
      ])
    } else if row.kind == "review-label" {
      block(sticky: true, prose(row.text))
    } else if row.kind == "review-power" {
      let stats = row
        .stats
        .pairs()
        .map(((label, value)) => [*#label:* #prose(value)])
      if calc.odd(stats.len()) {
        stats.push(table.cell(colspan: 2, stats.pop()))
      }
      table(
        columns: (1fr, 1fr),
        table.header(
          repeat: false,
          ..stats,
        ),
        table.cell(colspan: 2, breakable: row.description.len() > 3000, prose(
          row.description,
        )),
      )
    } else if row.kind == "abilities" {
      if row.rows.len() <= 6 {
        block(breakable: false, review-ability-table(row.rows, row.table))
      } else {
        review-ability-table(row.rows, row.table)
      }
    } else if row.kind == "table" {
      if row.data.columns.first() == "Level" and row.data.rows.len() <= 3 {
        block(breakable: false, titled-table(row.data))
      } else {
        titled-table(row.data)
      }
    } else {
      panic("Unknown review block: " + row.kind)
    }
  }
  pagebreak()
  book-index()
})
