#import table: cell, header

#let json_to_table(data) = {
    let col_widths = (15%,70%,15%)
    table(
      columns: col_widths,
      table.header(
        repeat:true,
          align(center + horizon)[*Available To*],
      align(center + horizon)[*Description*],
      align(center + horizon)[*Cost*],
      ),
      ..data.map( row =>
        (row.available, row.desc, row.cost)
      )
      .flatten()
    )
}


#let json_to_class(data) = {
    let col_widths = (15%,85%)
    heading(level: 3)[#data.title]
    text()[#data.description]

    table(
      columns: col_widths,
      table.header(
        repeat:true,
          align(center + horizon)[*Level*],
          align(center + horizon)[*Description*],
      ),
      ..data.levels.pairs().map(row => (
        text()[#row.at(0)],
        text()[#row.at(1).Description],
      )).flatten(),
      )

    text(style: "italic")[*Post 6th*]
    for ability in data.post_6th {
       align(left)[*#ability.name*: #ability.desc]
       align(left)[*Cost:* #ability.cost\pts #h(5%) *Table:* #ability.table]
    }
}
