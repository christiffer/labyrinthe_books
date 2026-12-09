#import "index.typ": index
#import "markdown.typ": prose

#let ability-table(data, t) = {
  let col_widths = (15%, 75%, 10%)
  table(
    columns: col_widths,
    table.header(
      repeat: true,
      align(center + horizon)[*Available To*],
      align(center + horizon)[*Description*],
      align(center + horizon)[*Cost*],
    ),
    ..data
      .map(row => (
        align(center)[#block(breakable: false, [
          #index[#row.index;; (*Table*: #t;; *Cost*: #row.cost)]
          #row.available])],
        block(breakable: false, prose(row.description)),
        align(center)[#block(breakable: false)[#row.cost]],
      ))
      .flatten()
  )
}

// `levels` is a list of `(level: 1, life: "30/10", description: "…")`; life and
// description are optional.
#let level-table(levels) = {
  let has_life = levels.any(row => "life" in row)

  let col_widths = if has_life { (10%, 10%, 80%) } else { (10%, 90%) }

  let header_content = if has_life {
    (
      align(center + horizon)[*Level*],
      align(center + horizon)[*Life*],
      align(center + horizon)[*Description*],
    )
  } else {
    (align(center + horizon)[*Level*], align(center + horizon)[*Description*])
  }

  let body_content = levels
    .map(row => {
      let level = align(center + horizon, strong(str(row.level)))
      let description = block(
        breakable: false,
        if "description" in row {
          prose(row.description)
        } else {
          text()[]
        },
      )

      if has_life {
        let life = align(center + horizon, if "life" in row {
          text()[#row.life]
        } else {
          text()[]
        })
        return (level, life, description)
      } else {
        return (level, description)
      }
    })
    .flatten()

  table(
    columns: col_widths,
    table.header(
      repeat: true,
      ..header_content,
    ),
    ..body_content
  )
}

#let class-entry(data) = {
  heading(level: 2)[#data.title]
  prose(data.description)

  // Class Abilities

  if "versions" in data {
    for version in data.versions {
      heading(level: 3)[#version.title]
      if "description" in version {
        prose(version.description)
      } else { [] }
      level-table(version.levels)
    }
  } else {
    level-table(data.levels)
  }

  // Notes and Post 6th Abilities
  if "notes" in data {
    text(style: "italic")[*Notes:*]
    linebreak()
    for note in data.notes {
      prose(note)
    }
  }

  if "post_6th" in data {
    text(style: "italic")[*Post 6th*]
    for ability in data.post_6th {
      let name = if "name" in ability {
        align(left)[*#ability.name*:]
      } else { [] }

      let desc = if "description" in ability {
        align(left, prose(ability.description))
      } else { [] }

      let max = if "max" in ability {
        pad([*Max:* #ability.max], right: 50%)
      } else { [] }

      let cost = if "cost" in ability {
        pad([*Cost:* #ability.cost\pts], right: 50%)
      } else { [] }

      let table-ref = if "table" in ability {
        pad([*Table:* #ability.table], right: 50%)
      } else { [] }

      if name != [] {
        grid(
          columns: (20%, 80%),
          name, desc,
        )
      } else {
        grid(
          columns: auto,
          desc,
        )
      }

      if cost != [] and table-ref != [] and max != [] {
        grid(
          columns: (30%, 30%, 30%),
          cost, table-ref, max,
        )
      }
    }
  }
}

// TODO: Make the notes column optional
// TODO: Make 7th and 8th level costs optional
#let cost-table(data) = {
  block(breakable: false)[
    #table(
      columns: (18%, 8%, 8%, 8%, 8%, 8%, 8%, 8%, 8%, 18%),
      fill: (_, y) => if y == 0 { gray },
      table.header(
        repeat: true,
        align(center + horizon)[*#data.title*],
        align(center + horizon)[*Lvl 1*],
        align(center + horizon)[*Lvl 2*],
        align(center + horizon)[*Lvl 3*],
        align(center + horizon)[*Lvl 4*],
        align(center + horizon)[*Lvl 5*],
        align(center + horizon)[*Lvl 6*],
        align(center + horizon)[*Lvl 7*],
        align(center + horizon)[*Lvl 8*],
        align(center + horizon)[*Notes*],
      ),
      ..data
        .options
        .map(option => {
          // costs: the cost of levels 1, 2, … in order. Levels 1-6 are
          // required (at() fails the build without them); 7 and 8 are optional.
          let costs = range(8).map(i => if i < 6 { option.costs.at(i) } else {
            option.costs.at(i, default: "-")
          })
          let notes = option.at("notes", default: none)
          let notes = if notes == none { "-" } else { prose(notes) }
          let cells = (option.class, ..costs, notes)
          cells.map(cell => align(center + horizon)[#cell])
        })
        .flatten(),
    )
  ]
}
