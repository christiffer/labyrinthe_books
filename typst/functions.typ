#import table: cell, header

#let json_to_table(data) = {
    let col_widths = (13%,77%,10%)
    table(
      columns: col_widths,
      table.header(
        repeat:true,
          align(center + horizon)[*Available To*],
      align(center + horizon)[*Description*],
      align(center + horizon)[*Cost*],
      ),
      ..data.map( row =>
        (
          block(breakable: false, row.available),
          block(breakable: false, row.desc.split("\n").join(linebreak())),
          block(breakable: false, align(center, row.cost)))
      )
      .flatten()
    )
}


#let json_to_class(data) = {
    let col_widths = (10%,90%)
    heading(level: 2)[#data.title]
    text()[#data.description]

    table(
      columns: col_widths,
      table.header(
        repeat:true,
          align(center + horizon)[*Level*],
          align(center + horizon)[*Description*],
      ),
      ..data.levels.pairs()
      .map(row => (
              align(center + horizon, strong(row.at(0))),
            block(
              breakable: false,
              text()[#row.at(1).Description]
            ),
          )
        ).flatten(),
      )

    text(style: "italic")[*Post 6th*]
    for ability in data.post_6th {
       align(left)[*#ability.name*: #ability.desc]
       align(left)[*Cost:* #ability.cost\pts #h(5%) *Table:* #ability.table]
    }
}
