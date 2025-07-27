#import table: cell, header

#let json_to_table(data) = {
    let col_widths = (15%,75%,10%)
    table(
      columns: col_widths,
      table.header(
        repeat:true,
          align(center + horizon)[*Available To*],
      align(center + horizon)[*Description*],
      align(center + horizon)[*Cost*],
      ),
      ..data.map( row => (
          align(center)[#block(breakable: false, row.available)],
          block(breakable: false, row.desc.split("\n").join(linebreak())),
          align(center)[#block(breakable: false, row.cost)],
        )
      ).flatten()
    )
}

#let class_table(class_data) = {
    let has_life = class_data.values().any(level => "life" in level.keys())

    let col_widths = if has_life { (10%, 10%, 80%) } else { (10%, 90%) }

    let header_content = if has_life {
      (align(center + horizon)[*Level*], align(center + horizon)[*Life*], align(center + horizon)[*Description*])
    } else {
      (align(center + horizon)[*Level*], align(center + horizon)[*Description*])
    }

    let body_content = class_data.pairs().map(row => {
      let level = align(center + horizon, strong(row.at(0)))
      let description = block(
        breakable: false,
        if "description" in row.at(1).keys() {
          text()[#row.at(1).description]
        } else {
          text()[]
        }
      )

      if has_life {
        let life = align(center,
          if "life" in row.at(1).keys() {
            text()[#row.at(1).life]
          } else {
            text()[]
          }
        )
        return (level, life, description)
      } else {
        return (level, description)
      }
    }).flatten()

    table(
        columns: col_widths,
        table.header(
          repeat:true,
          ..header_content
        ),
        ..body_content
    )
}

#let json_to_class(data) = {
    heading(level: 2)[#data.title]
    text()[#data.description]

    // Class Abilities

    if "versions" in data.keys() {
        for version in data.versions {
          heading(level: 3)[#version.title]
          if "description" in version.keys(){
            text()[#version.description]
          } else {[]}
          class_table(version.levels)
        }
      } else {
        class_table(data.levels)
      }

    // Notes and Post 6th Abilities
    if "notes" in data.keys() {
      text(style: "italic")[*Notes:*]
      linebreak()
      for note in data.notes {
        text()[#note]
      }
    }

    if "post_6th" in data.keys() {

      text(style: "italic")[*Post 6th*]
      for ability in data.post_6th {
        let name = if "name" in ability.keys() {
          align(left)[*#ability.name*:]
        } else {[]}

        let desc = if "desc" in ability.keys() {
          align(left)[#ability.desc]
        } else {[]}

        let max = if "max" in ability.keys() {
          pad([*Max:* #ability.max], right: 50%)
        } else {[]}

        let cost = if "cost" in ability.keys() {
          pad([*Cost:* #ability.cost\pts], right: 50%)
        } else {[]}

        let table = if "table" in ability.keys() {
          pad([*Table:* #ability.table], right: 50%)
        } else {[]}

        if name != [] {
          grid(
            columns: (20%, 80%),
            name,desc,
          )
        } else {
          grid(
            columns: (auto),
            desc
          )
        }

        if cost != [] and table != [] and max != [] {
          grid(
            columns: (30%, 30%, 30%),
            cost,
            table,
            max
          )
        }
      }
    }
}
