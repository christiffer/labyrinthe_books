#import "index.typ": index
#import "markdown.typ": prose
#import "refs.typ": anchor, anchor-id, shared-from, slug, xref
#import "theme.typ": accent, header-fill, retained-colour

// The cells of one post-8th ability (`{title, index?, stats, description?}`,
// post-8th-ability.schema.json) as an ability-table row: its title in bold,
// its description, with any other stat after it (e.g. Max), except T: the
// table number, which the heading gives, then its Available To and Cost stats.
// A stat printed on several rows (a list, e.g. one Available To and Cost per
// class) gives a row per item beside the one title and description. It is
// indexed and a reference target under its title, or under its `index` term
// with its table `t` and cost. `source` is the root-relative path of its
// file when it is another book's (shared content, marked for the rules index).
#let power-row(data, t, source: none) = {
  let as-list(v) = if type(v) == array { v } else { (v,) }
  let available = as-list(data.stats.at("Available To"))
  let cost = as-list(data.stats.at("Cost"))
  let n = calc.max(available.len(), cost.len())
  let others = data
    .stats
    .pairs()
    .filter(((label, _)) => label not in ("Available To", "Cost", "T"))
  let desc = data.at("description", default: "")
  // A word of the title wider than its narrow column ("[Tanashiwara]") may
  // hyphenate; the others keep whole. (On the site, tables scroll instead.)
  let name = context if target() == "html" { strong(data.title) } else {
    layout(size => data
      .title
      .split(" ")
      .map(w => if measure(strong(w)).width > size.width {
        text(hyphenate: true, strong(w))
      } else { strong(w) })
      .join(" "))
  }
  let title = {
    if source != none { shared-from(source, after: 1) }
    if "index" in data {
      anchor(data.index, kind: "post-8th-ability")
      index[#data.index;; (*Table*: #t;; *Cost*: #cost.first())]
    } else {
      anchor(data.title, kind: "post-8th-ability")
      index(data.title)
    }
    anchor-id(data, kind: "post-8th-ability")
    name
  }
  // A description longer than about half a page may break across pages. An
  // ability that is only a name has none: a dash shows the cell is empty on
  // purpose.
  let description = block(breakable: desc.len() > 1500, {
    if desc != "" { prose(desc) } else if others.len() == 0 {
      align(center)[—]
    }
    for (label, value) in others {
      parbreak()
      [*#label:* #as-list(value).map(v => [#v]).join([, ])]
    }
  })
  // A value is Markdown, as a description is, so that it may hold a
  // reference (#554). It may break before "(" and after "/", so that a long
  // cost ("50pts*(Max 3)", "10pts/Spirit Point*") fits its narrow column
  // (not the "(" of a link's "](").
  let breakable(v) = prose(
    str(v)
      .replace(regex("(^|[^\]])\("), m => m.captures.at(0) + "\u{200B}(")
      .replace("/", "/\u{200B}"),
  )
  // A single value beside several rows spans them all.
  let cell(values, i) = if values.len() == n {
    (align(center, breakable(values.at(i))),)
  } else if values.len() == 1 and i == 0 {
    (table.cell(rowspan: n, align(center, breakable(values.first()))),)
  } else if values.len() != 1 {
    panic(data.title + ": its Available To and Cost lists differ in length")
  } else { () }
  range(n)
    .map(i => (
      ..if i == 0 {
        (
          table.cell(rowspan: n, title),
          table.cell(rowspan: n, description),
        )
      },
      ..cell(available, i),
      ..cell(cost, i),
    ))
    .flatten()
}

// A table of abilities to buy (a post-8th table): each one's title, its
// description, who may buy it and its cost. Each row is a post-8th ability
// (see power-row), or the root-relative path of one's file (shared content,
// #161). `t` is the table's name or number, for the index.
#let ability-table(data, t) = {
  let col_widths = (19%, 53%, 16%, 12%)
  table(
    columns: col_widths,
    fill: header-fill,
    table.header(
      repeat: true,
      align(center + horizon)[*Title*],
      align(center + horizon)[*Description*],
      align(center + horizon)[*Available To*],
      align(center + horizon)[*Cost*],
    ),
    ..data
      .map(row => if type(row) == str {
        power-row(yaml(row), t, source: row)
      } else { power-row(row, t) })
      .flatten()
  )
}

// The optional columns a level row can have, in table order, with headers.
#let level-columns = (
  ("life", "Life"),
  ("tblp", "TBLP"),
  ("loc", "LOC"),
  ("winter", "Winter"),
  ("autumn", "Autumn"),
  ("spring", "Spring"),
  ("summer", "Summer"),
)

// `levels` is a list of `(level: 1, life: "30/10", description: "…")`. Every
// key but `level` is optional; a table gets a column for each key that some
// row has (see level-columns), and a Description column unless the rows only
// use the other columns. `life` is a row labelled "Life" printed above the
// levels, as a dictionary of column values (e.g. a Seasonal Elf's life per
// season).
#let level-table(levels, life: none) = {
  let rows = if life == none { levels } else {
    ((level: "Life", ..life), ..levels)
  }
  let extras = level-columns.filter(((key, _)) => rows.any(row => key in row))
  let has_description = (
    extras.len() == 0
      or levels.any(row => "description" in row)
      or extras.all(((key, _)) => key in ("life", "tblp", "loc"))
  )

  let col_widths = if extras.len() == 0 { (10%, 90%) } else if (
    extras.len() == 1 and extras.first().first() == "life" and has_description
  ) { (10%, 10%, 80%) } else {
    (
      10%,
      ..extras.map(_ => if has_description { auto } else { 1fr }),
      ..if has_description { (1fr,) },
    )
  }

  let header_content = (
    align(center + horizon)[*Level*],
    ..extras.map(((_, name)) => align(center + horizon)[*#name*]),
    ..if has_description { (align(center + horizon)[*Description*],) },
  )

  let body_content = rows
    .map(row => {
      let level = align(center + horizon, strong(str(row.level)))
      let cells = extras.map(((key, _)) => align(
        center + horizon,
        if key in row {
          // Life, TBLP and LOC are plain values; season cells are Markdown.
          if key in ("life", "tblp", "loc") [#row.at(key)] else {
            prose(row.at(key))
          }
        } else { text()[] },
      ))
      let description = block(
        breakable: false,
        if "description" in row {
          prose(row.description)
        } else {
          text()[]
        },
      )
      (level, ..cells, ..if has_description { (description,) })
    })
    .flatten()

  table(
    columns: col_widths,
    fill: header-fill,
    table.header(
      repeat: true,
      ..header_content,
    ),
    ..body_content
  )
}

// A titled table: `{title?, note?, columns, rows, after?}`, with the columns as printed
// and each row a list of cells (numbers or Markdown). A column whose cells
// include text longer than 12 characters is left-aligned and shares the spare
// width; the others are centred and as narrow as they can be (or all share
// the width if no column is left-aligned). The header repeats across pages; a
// table printed without one has empty column titles, and gets no header.
// With `rotate_headers: true` (wide grids such as class × skill availability)
// every header but the first reads upwards, the first column takes the spare
// width and the others are as narrow as they can be. HTML keeps them upright.
// `label: true` prints the title as a bold line instead of a heading (a class's
// by-level tables, which every class has under the same titles).
#let titled-table(data, label: false) = {
  if "title" in data {
    if label {
      block(sticky: true, par(strong(data.title)))
    } else {
      heading(level: 3, supplement: [table])[#data.title]
    }
  }
  // The heading keeps with the next block; the note keeps with the table.
  if "note" in data {
    block(sticky: true, prose(data.note))
  }
  let n = data.columns.len()
  let is-left = range(n).map(i => data.rows.any(row => (
    i < row.len() and type(row.at(i)) == str and row.at(i).len() > 12
  )))
  let rotated = data.at("rotate_headers", default: false)
  if rotated { is-left = range(n).map(i => i == 0) }
  let any-left = is-left.any(x => x)
  let header(i, c) = if rotated and i > 0 {
    context if target() == "html" { strong(c) } else {
      rotate(-90deg, reflow: true, strong(c))
    }
  } else { strong(c) }
  table(
    columns: if "widths" in data { data.widths.map(w => w * 1fr) } else {
      is-left.map(l => if l or not any-left { 1fr } else { auto })
    },
    fill: if data.columns.any(c => c != "") { header-fill },
    align: (x, y) => (
      (if is-left.at(x) { left } else { center })
        + (if rotated and y == 0 { bottom } else { horizon })
    ),
    ..if data.columns.any(c => c != "") {
      (
        table.header(
          repeat: true,
          ..data.columns.enumerate().map(((i, c)) => header(i, c)),
        ),
      )
    },
    ..data
      .rows
      .map(row => range(n).map(i => {
        let cell = row.at(i, default: "")
        if type(cell) == str { prose(cell) } else [#cell]
      }))
      .flatten(),
  )
  // Text printed after the table, before whatever follows it.
  if "after" in data {
    prose(data.after)
  }
}

// A life scale (a titled table: the race and class, then a column per level)
// with only the columns at the indices `levels`, headed `labels`, on one page.
#let life-scale(data, levels, labels, rows: auto) = block(
  breakable: false,
  table(
    columns: (if levels.len() > 1 { 5fr } else { 1fr },)
      + levels.map(_ => if levels.len() > 1 { 1fr } else { auto }),
    align: (x, _) => (if x == 0 { left } else { center }) + horizon,
    fill: header-fill,
    table.header(
      repeat: true,
      strong(data.columns.first()),
      ..labels.map(strong),
    ),
    ..(if rows == auto { data.rows } else { rows })
      .map(row => (0, ..levels).map(i => prose(row.at(i))))
      .flatten(),
  ),
)

// A book's life scale appendix (#600): the life of a new, 8th level character of
// each race and class, from the full scales in the data folder `folder`, with
// each scale's note and the text after it. `title` is the heading in Evolution
// (Classes) that the full scales are under (life-scales-by-level), linked here.
#let life-scales-at-8th(files, folder, title) = {
  [The life of a new, 8th level character is below. For characters
    multi-classing into one of these classes, life at each level is under
    #xref("evolution-classes:" + slug(title), title) in Evolution (Classes).]
  parbreak()
  for path in files.at(folder) {
    shared-from(path)
    let data = yaml(path)
    let eighth = data.columns.position(c => c.contains("8th"))
    let scale(rows) = life-scale(data, (eighth,), ("Life",), rows: rows)
    if "note" in data { block(sticky: true, prose(data.note)) }
    // A long scale is set in two halves side by side.
    let n = data.rows.len()
    if n > 10 {
      let half = calc.ceil(n / 2)
      block(breakable: false, grid(
        columns: (1fr, 1fr),
        column-gutter: 1em,
        scale(data.rows.slice(0, half)), scale(data.rows.slice(half)),
      ))
    } else { scale(data.rows) }
    if "after" in data { prose(data.after) }
  }
}

// The full scales of one book's appendix, 1st to 8th level, for Evolution
// (Classes) (#600): the files at `paths` (root-relative), shared content
// (#161). `appendix` is the title of the appendix, which it points back at.
#let life-scales-by-level(title, appendix, paths) = {
  heading(level: 2, title)
  let book = paths.first().split("/").at(2)
  block(
    sticky: true,
    par(emph[For new characters and racial variations, see
      #xref(book + ":" + slug(appendix), appendix) in #yaml("/books/" + book + "/book.yaml").title.]),
  )
  for path in paths {
    shared-from(path)
    let data = yaml(path)
    if "note" in data { block(sticky: true, prose(data.note)) }
    let levels = range(1, data.columns.len())
    life-scale(data, levels, data.columns.slice(1))
    if "after" in data { prose(data.after) }
  }
}

// The tables of a class that show it level by level: those marked `by_level`,
// or its `levels`.
#let by-level-tables(data) = (
  data.at("tables", default: ()).filter(t => t.at("by_level", default: false))
)

// The title of a class's by-level tables in Evolution (Classes), "Assassin by
// Level": a title of its own, so it can't clash with a class of that book.
#let by-level-title(data) = data.title + " by Level"

// A class's finished 8th-level character (`at_8th`, class.schema.json, #600):
// a row of life, power and armour, the weapon skills and abilities as lines,
// the skill slots with their skill levels, the specialist choices and notes.
// Every value is printed as written (scripts/check-at-8th.sh compares them
// with the by-level tables), so a changes PDF can mark it.
#let at-8th-section(data) = {
  let c = data.at_8th
  let life = "Life"
  if "life_race" in c { life += " (" + c.life_race + ")" }
  let power = c.at("power", default: (:))
  let stats = (
    (life, c.at("life", default: none)),
    ("Mana", power.at("mana", default: none)),
    ("Spirits", power.at("spirits", default: none)),
    ("Earthpower", power.at("earthpower", default: none)),
    ("Dexterity AC", c.at("dexterity_ac", default: none)),
    ..c.at("other_stats", default: (:)).pairs(),
    ("Max AC", c.at("max_ac", default: none)),
    ("Armour", c.at("armour", default: none)),
    ("Shield", c.at("shield", default: none)),
  ).filter(((_, value)) => value != none)
  table(
    columns: stats.map(((label, _)) => if label == "Armour" { 1.7fr } else if (
      label.starts-with("Life (")
    ) { 1.4fr } else if label == "Dexterity AC" { 1.25fr } else { 1fr }),
    align: center + horizon,
    fill: header-fill,
    table.header(..stats.map(((label, _)) => strong(label))),
    ..stats.map(((_, value)) => prose(str(value))),
  )
  // Items on one line, parted by semicolons if one has a comma of its own.
  let line(label, items) = {
    let sep = if items.any(i => i.contains(",")) { "; " } else { ", " }
    prose("**" + label + ":** " + items.join(sep))
    parbreak()
  }
  if "weapon_skills" in c { line("Weapon skills", c.weapon_skills) }
  if "abilities" in c { line("Abilities", c.abilities) }
  if "skills" in c {
    table(
      columns: (1fr, auto),
      align: (left + horizon, center + horizon),
      fill: header-fill,
      table.header(
        repeat: true,
        strong[Skill], strong[Skill level],
      ),
      ..c
        .skills
        .map(s => (
          prose(
            if "choose" in s { s.choose + " of your choice" } else { s.skill },
          ),
          [#s.level],
        ))
        .flatten(),
    )
  }
  // Before the specialist skills, so that a note on the skill levels follows
  // their table.
  for note in c.at("notes", default: ()) {
    prose(note)
    parbreak()
  }
  if "specialist_skills" in c {
    line("Specialist skills", (c.specialist_skills,))
  }
}

// A standard class's by-level tables, for Evolution (Classes) (#600): the class
// file at `path` (root-relative), which its own book prints as an 8th-level
// character. Shared content (#161), pointing back at the class's page.
#let by-level-entry(path) = {
  let data = yaml(path)
  let book = path.split("/").at(2)
  shared-from(path, after: 1)
  heading(level: 2, supplement: [table], by-level-title(data))
  index(data.title)
  // Kept with the first table.
  block(
    sticky: true,
    par(emph[For the class itself, its restrictions and what its abilities do,
      see #xref(
        book + ":" + data.at("id", default: slug(data.title)),
        data.title,
      ) in #yaml("/books/" + book + "/book.yaml").title.]),
  )
  if "levels" in data { level-table(data.levels) }
  for t in by-level-tables(data) {
    // The text after it stays on the class's page.
    let _ = t.remove("after", default: none)
    block(breakable: false, titled-table(t, label: true))
  }
}

// A class. With an `at_8th` section it prints the finished 8th-level character
// in place of its by-level tables, which Evolution (Classes) prints
// (by-level-entry): the other tables, and the text after every table
// (`after`: armour rules, ability descriptions), stay here. `body` is content
// a chapter prints as part of the class, before its notes (a class whose text
// interleaves with tables that aren't its own, e.g. the Wizard).
#let class-entry(data, body: none) = {
  let at-8th = "at_8th" in data
  heading(level: 2, supplement: [class])[#data.title]
  anchor-id(data, kind: "class")
  // Background before the rules, kept apart so another book can print it on
  // its own (shared content, #161).
  if "background" in data {
    prose(data.background)
    parbreak()
  }
  if "description" in data {
    prose(data.description)
  }

  // Restrictions, as a list after the description. (`path_cost` isn't
  // rendered: the description states it.)
  if "restrictions" in data {
    list(..data.restrictions.map(prose))
  }

  if at-8th { block(breakable: false, at-8th-section(data)) }

  // Class Abilities

  if "versions" in data {
    for version in data.versions {
      heading(level: 3)[#version.title]
      if "description" in version {
        prose(version.description)
      } else { [] }
      level-table(version.levels)
    }
  } else if "tables" in data {
    for t in data.tables {
      if at-8th and t.at("by_level", default: false) {
        prose(t.at("after", default: none))
        parbreak()
      } else { titled-table(t) }
    }
  } else if "levels" in data and not at-8th {
    level-table(data.levels)
  }
  if "levels_note" in data {
    prose(data.levels_note)
  }

  // Abilities the level table refers to, each as "Name: description".
  for ability in data.at("abilities", default: ()) {
    [*#ability.name:* #prose(ability.description)]
    parbreak()
  }

  body

  // Notes and Post 6th Abilities, each note its own paragraph.
  if "notes" in data {
    text(style: "italic")[*Notes:*]
    parbreak()
    for note in data.notes {
      prose(note)
      parbreak()
    }
  }

  if "post_6th" in data {
    text(style: "italic")[*Post 6th:*]
    parbreak()
    for ability in data.post_6th {
      let name = if "name" in ability {
        align(left)[*#ability.name*:]
      } else { [] }

      let desc = if "description" in ability {
        align(left, prose(ability.description))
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

      // Whichever of cost, table and max the ability has, on one line.
      let details = (
        ("cost", "Cost", v => [#v\pts]),
        ("table", "Table", v => [#v]),
        ("max", "Max", v => [#v]),
      )
        .filter(((key, ..)) => key in ability)
        .map(((key, label, fmt)) => [*#label:* #fmt(ability.at(key))])
      if details.len() > 0 {
        grid(
          columns: (30%,) * details.len(),
          ..details,
        )
      }
    }
  }

  if "post_8th" in data {
    heading(level: 3)[Post-8th Level Development]
    // A short one keeps with the pointer to the by-level tables after it.
    if at-8th and data.post_8th.len() < 600 {
      block(sticky: true, {
        prose(data.post_8th)
        parbreak()
      })
    } else { prose(data.post_8th) }
  }
  for t in data.at("post_8th_tables", default: ()) {
    titled-table(t)
  }

  if at-8th {
    let title = by-level-title(data)
    par(emph[Multi-classing into #data.title? See
      #xref("evolution-classes:" + slug(title), title) in Evolution (Classes).])
  }
}

// A multi-class (or multi-race) cost table:
// `{title, options: [{class, costs, notes?}]}`. `costs` are the cost of levels
// 1, 2, …; the table has as many level columns as the longest row (at least
// 6), and a Notes column only if some row has notes. It may break across pages
// between rows; the header repeats.
#let cost-table(data) = {
  let n = calc.max(6, ..data.options.map(option => option.costs.len()))
  let has-notes = data.options.any(option => "notes" in option)
  let level-width = if has-notes { 57% / n } else { 82% / n }
  table(
    columns: (18%,) + (level-width,) * n + if has-notes { (1fr,) } else { () },
    fill: header-fill,
    align: center + horizon,
    table.header(
      repeat: true,
      [*#data.title*],
      ..range(1, n + 1).map(i => [*Lvl #i*]),
      ..if has-notes { ([*Notes*],) },
    ),
    ..data
      .options
      .map(option => {
        // Levels 1-6 are required (at() fails the build without them).
        let costs = range(n).map(i => if i < 6 { option.costs.at(i) } else {
          option.costs.at(i, default: "N/A")
        })
        let notes = option.at("notes", default: none)
        let notes = if notes == none { "-" } else { prose(notes) }
        (option.class, ..costs.map(c => [#c]), ..if has-notes { (notes,) })
      })
      .flatten(),
  )
}

// A race or multi-race: title, alignment and life, description, level table,
// notes and post-6th text. Every field but the title is optional.
#let race-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [race])[#data.title]
  anchor-id(data, kind: "race")
  index(data.title)
  // The entry's own `###` sub-headings sit one level below it.
  let prose = prose.with(h1-level: heading-level - 1)
  // A life given per column (e.g. per season) is a row of the level table instead.
  let life = data.at("life", default: none)
  let life-row = if type(life) == dictionary { life }
  // Background before the rules, kept apart so another book can print it on
  // its own (shared content, #161).
  if "background" in data {
    prose(data.background)
    parbreak()
  }
  if "alignment" in data [*Alignment:* #data.alignment \ ]
  if type(life) == str [*Life:* #life \ ]
  prose(data.at("description", default: none))
  if "levels" in data { level-table(data.levels, life: life-row) }
  prose(data.at("notes", default: none))
  if "post_6th" in data {
    text(style: "italic")[*Post 6th*]
    prose(data.post_6th)
  }
  if "class_options" in data {
    // Columns are the first row's keys; headers are the keys in Title Case.
    let keys = data.class_options.first().keys()
    let title-case(key) = key
      .split("_")
      .map(w => upper(w.first()) + w.slice(1))
      .join(" ")
    table(
      columns: keys.len(),
      align: (x, _) => if x == 0 { left } else { center },
      fill: header-fill,
      table.header(repeat: true, ..keys.map(k => strong(title-case(k)))),
      ..data
        .class_options
        .map(row => keys.map(k => row.at(k, default: "")))
        .flatten()
    )
  }
}

// A race's post-8th ability table (`{title, prerequisite?, entries}`), headed
// like every post-8th table: "Tribal Table 1 (0pts)".
#let race-table(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [race-table])[#data.title#if (
      "prerequisite" in data
    ) [
      (#data.prerequisite)]]
  ability-table(data.entries, data.title)
}

// A status's rank table: "Rank n" beside its effects.
#let rank-table(ranks, title: "Effects") = table(
  columns: (12%, 88%),
  fill: header-fill,
  table.header(
    repeat: true,
    align(center + horizon)[*Rank*], align(center + horizon)[*#title*],
  ),
  ..ranks
    .map(row => (
      align(center + horizon, strong[Rank #row.rank]),
      block(breakable: false, prose(row.effects)),
    ))
    .flatten(),
)

// A status cost table (`{costs: [{class, costs}], notes?}`): the cost of each
// rank, a row per class (or kind), with notes (footnotes) under it.
#let status-costs(data) = {
  let n = calc.max(..data.costs.map(row => row.costs.len()))
  table(
    columns: (auto,) + (1fr,) * n,
    align: center + horizon,
    fill: header-fill,
    table.header(
      repeat: true,
      [],
      ..range(1, n + 1).map(i => strong(str(i))),
    ),
    ..data
      .costs
      .map(row => (
        row.class,
        ..range(n).map(i => [#row.costs.at(i, default: "-")]),
      ))
      .flatten(),
  )
  prose(data.at("notes", default: none))
}

// A status (`{title, description?, ranks | rank_tables | stages, notes?,
// costs?}`), in the order the source prints it: description, rank tables or
// stages, notes, costs. A stage's heading line gives its cost and table.
#let status-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [status])[#data.title]
  anchor-id(data, kind: "status")
  index(data.title)
  let prose = prose.with(h1-level: heading-level - 1)
  prose(data.at("description", default: none))
  if "ranks" in data { rank-table(data.ranks) }
  for t in data.at("rank_tables", default: ()) {
    prose(t.at("description", default: none))
    rank-table(t.ranks, title: t.title)
  }
  for s in data.at("stages", default: ()) {
    block(below: 0.65em, emph(strong[
      Stage #s.stage – Cost: #s.cost, Table: #s.table
    ]))
    prose(s.effects)
  }
  prose(data.at("notes", default: none))
  if "costs" in data { status-costs((costs: data.costs)) }
}

// HTML can't use a book's fonts, so the web site shows a cipher as an SVG image.
#let cipher-frame(t) = context if target() == "html" {
  html.frame(block(width: 12cm, t))
} else { t }

// A letter-substitution cipher: A–Z, each beside its glyph in `font`, in two
// halves side by side (A–M, N–Z), as printed for the Calabrim 'Scratching
// Tongue'. `font` must be one the build ships (books/lib/fonts/). With
// `lowercase: true` the glyphs are typed as lowercase letters (Mana Glyphs).
// Letters in `plain` have no glyph in the script and are printed as themselves
// (Ogham's J, K, V, W, X). `keys` maps a letter to what is typed for it
// instead, for a letter the script spells with others (Mana Glyphs' Q is K W).
// `letters` gives other letters (e.g. a lower-case table) in the same layout.
// Letters in `blank` have no glyph and their glyph cell is left empty (The
// Druids Way's Ogham tables).
#let cipher-table(
  font,
  letters: "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
  lowercase: false,
  plain: "",
  blank: "",
  keys: (:),
) = {
  let letters = letters.clusters()
  let half = calc.ceil(letters.len() / 2)
  let glyph(l) = if blank.contains(l) { [] } else if plain.contains(l) {
    text(size: 20pt)[#l]
  } else {
    let typed = keys.at(l, default: l)
    text(font: font, size: 20pt, fallback: false)[#if lowercase {
      lower(typed)
    } else { typed }]
  }
  let cell(l) = if l == none { ([], []) } else {
    (text(size: 20pt, weight: "bold")[#l], glyph(l))
  }
  cipher-frame(block(breakable: false, table(
    columns: (1fr,) * 4,
    align: center + horizon,
    inset: 8pt,
    ..range(half)
      .map(i => (
        ..cell(letters.at(i)),
        ..cell(letters.at(i + half, default: none)),
      ))
      .flatten(),
  )))
}

// More of a cipher in `font` (see cipher-table): a row of what the symbols
// stand for (numbers, letter pairs), and under it the symbols. `pairs` is a
// list of (label, the characters typed in `font`), e.g. (("TH", "["),).
#let cipher-row(font, pairs) = cipher-frame(block(breakable: false, table(
  columns: (1fr,) * pairs.len(),
  align: center + horizon,
  inset: 8pt,
  ..pairs.map(((label, _)) => text(size: 14pt, weight: "bold", label)),
  ..pairs.map(((_, glyphs)) => text(
    font: font,
    size: 20pt,
    fallback: false,
    glyphs,
  )),
)))

// A power (`{title, stats, description}`): a neuronic ability, spell, miracle
// or evocation, as printed: its title, its stats (Range, TBLP, Duration,
// Immunities, … in the source's order) two to a row, then its description.
#let power-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [power])[#data.title]
  anchor-id(data, kind: "power")
  index(data.title)
  // A stat printed on several rows is a list: one line per row.
  let stats = data
    .stats
    .pairs()
    .map(((label, value)) => {
      let value = if type(value) == array {
        value.map(v => [#v]).join(linebreak())
      } else [#value]
      [*#label:* #value]
    })
  if calc.odd(stats.len()) {
    stats.push(table.cell(colspan: 2, stats.pop()))
  }
  // The stats are a header so they never sit at a page's foot without the
  // description; a description under about 3000 characters isn't split.
  table(
    columns: (1fr, 1fr),
    table.header(
      repeat: false,
      ..stats,
    ),
    table.cell(
      colspan: 2,
      breakable: data.description.len() > 3000,
      prose(data.description, h1-level: heading-level - 1),
    ),
  )
}

// A feature (`{title, prerequisite?, description}`): a titled entry with a
// prerequisite line under its title, e.g. a Cities and Wilds archetype. The
// prerequisite is in red italics, kept with the title and the description.
#let feature-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [feature])[#data.title]
  anchor-id(data, kind: "feature")
  index(data.title)
  if "prerequisite" in data {
    block(sticky: true, below: 0.65em, text(
      fill: accent,
      emph(prose(data.prerequisite)),
    ))
  }
  prose(data.description, h1-level: heading-level - 1)
  if "image" in data {
    align(center, image(data.image, width: 70%))
  }
}

// An entry built up in levels, each with its own requirement and effects (a
// Capital Building): `{title, stats?, description?, levels}`. The `stats`
// ("Council Member: Governor") are italic lines under the title. Each level
// (`{level, score?, score_note?, description?, stats?}`) is headed "Level n -
// score", with any note in small type after it, then its description and its
// stats ("Effect", "Upgrade") as labels beside their values, indented.
#let levelled-entry(data, heading-level: 3) = {
  heading(level: heading-level, supplement: [levelled])[#data.title]
  anchor-id(data, kind: "levelled")
  index(data.title)
  let prose = prose.with(h1-level: heading-level - 1)
  let stats = data.at("stats", default: (:))
  if stats.len() > 0 {
    block(below: 0.65em, text(fill: accent, emph(
      stats.pairs().map(((label, value)) => [#label: #value]).join(linebreak()),
    )))
  }
  prose(data.at("description", default: none))
  // The levels are indented in a PDF; HTML can't pad, and needn't.
  let indent(body) = context if target() == "html" { body } else {
    pad(left: 1.5em, body)
  }
  for l in data.levels {
    indent({
      block(above: 1.2em, below: 0.5em, sticky: true, text(
        fill: accent,
        smallcaps({
          [Level #l.level]
          if "score" in l { " - " + str(l.score) }
          if "score_note" in l { [ #text(0.7em)[(#l.score_note)]] }
        }),
      ))
      prose(l.at("description", default: none))
      let rows = l.at("stats", default: (:))
      if rows.len() > 0 {
        grid(
          columns: (auto, 1fr),
          column-gutter: 1.5em,
          row-gutter: 0.65em,
          ..rows
            .pairs()
            .map(((label, value)) => (smallcaps[#label:], prose(str(value))))
            .flatten(),
        )
      }
    })
  }
}

// An entry whose stats are printed one to a line (`{title, note?, subtitle?,
// stats?, description?}`): a building, a ship or a troop, as printed: its
// title, a note in red italics (a condition, e.g. "Requires 2 squares"), an
// unlabelled line (a troop's "3/3 - Spiritual"), its stats (Creation Cost,
// Output, Upkeep, …, or Crew, Starboard Flank, …, in the source's order), then
// its description. Stat values are Markdown, so they can hold references.
#let stat-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [stat])[#data.title]
  anchor-id(data, kind: "stat")
  index(data.title)
  let lines = data
    .at("stats", default: (:))
    .pairs()
    .map(((label, value)) => "**" + label + ":** " + str(value))
  if "subtitle" in data { lines.insert(0, data.subtitle) }
  // The note and stats are one paragraph, kept together, a line each.
  block(breakable: false, {
    if "note" in data {
      text(fill: accent, emph(data.note))
      if lines.len() > 0 { linebreak() }
    }
    prose(lines.join("\\\n"))
  })
  prose(data.at("description", default: none), h1-level: heading-level - 1)
}

// Text the source prints in blue: retained from an older source.
#let retained-text(retained, body) = if retained {
  set text(fill: retained-colour)
  body
} else { body }

// A guild, church or faction (`{title, officers?, description?, retained?,
// sections?}`, guild.schema.json), as the Guild Directory prints it: its
// title, the officer lines under it ("Guild Head …"), then its sections in
// order. A section's label ("PRE-REQUISITES", "Guild Benefits") is a red bold
// line, not a heading, since every guild has the same ones; then its
// description, its table (a miracle list, a status table), its benefits (a
// Tier | Benefits table) and its powers (a denominational miracle), which are
// headings and reference targets a level below the entry. Anything marked
// `retained` is in the source's blue.
// Markdown prose that includes power files: a line
// `<!-- power: /books/<book>/data/….yaml -->` in the text renders that file
// with `power-entry` in its place (shared content, #161), e.g. a church's
// denominational miracle, which Words From Above owns.
#let prose-with-powers(text, heading-level: 4, ..args) = {
  let marker = regex("<!-- power: (\\S+) -->")
  let at = 0
  for m in text.matches(marker) {
    prose(text.slice(at, m.start), ..args)
    shared-from(m.captures.at(0), after: 1)
    power-entry(yaml(m.captures.at(0)), heading-level: heading-level)
    at = m.end
  }
  prose(text.slice(at), ..args)
}

// The sections of a Divine Guidance church that a guild of its faith prints
// (guild-entry's `faith`), by the start of their heading.
#let faith-sections = (
  "prerequisites",
  "pre-requisites",
  "restrictions",
  "miracle list",
  "denominational miracle",
  "ethos",
  "membership",
)

// A church's essentials from its Divine Guidance file: the lines under its
// title (officers, deity, prerequisites), then its sections in
// `faith-sections`, each under a red label, then a pointer to the whole
// church in Divine Guidance.
//
// `marked` is the file's text with its changes marked, in a changes PDF
// (scripts/changes.py), for a guild that used to print words of its own.
#let faith-essentials(
  path,
  label-block,
  heading-level: 3,
  marked: none,
  ..args,
) = {
  shared-from(path, heading: false) // its title isn't printed
  let lines = (if marked == none { read(path) } else { marked }).split("\n")
  let title = lines.at(0).trim("#").trim()
  let parts = lines.slice(1).join("\n").split(regex("(?m)^### "))
  prose-with-powers(parts.at(0), heading-level: heading-level, ..args)
  for part in parts.slice(1) {
    let (head, ..body) = part.split("\n")
    let plain = lower(head.replace(regex("[\u{e001}-\u{e004}]"), ""))
    if faith-sections.any(s => plain.starts-with(s)) {
      label-block(head)
      prose-with-powers(body.join("\n"), heading-level: heading-level, ..args)
    }
  }
  let kind = if path.contains("/churches/") { "church" } else { "faith" }
  par(emph[See #xref("divine-guidance:" + slug(title), title) in Divine
    Guidance for the whole #kind.])
}

#let guild-entry(data, heading-level: 2) = {
  heading(level: heading-level, supplement: [guild], retained-text(
    data.at("retained", default: false),
    text(data.title),
  ))
  anchor-id(data, kind: "guild")
  index(data.title)
  // Each piece of prose is its own paragraph: the last officer line, the
  // description and an unlabelled section don't run into each other (#573).
  let markdown = prose
  let prose(..args) = {
    markdown(h1-level: heading-level - 1, ..args)
    parbreak()
  }
  let label-block(body) = block(above: 1.2em, below: 0.65em, sticky: true, text(
    fill: accent,
    weight: "bold",
    body,
  ))
  retained-text(data.at("retained", default: false), {
    // A church's faith text is Divine Guidance's (shared content).
    if "faith" in data {
      faith-essentials(
        data.faith,
        label-block,
        heading-level: heading-level + 1,
        marked: data.at("faith-marked", default: none),
        h1-level: heading-level - 1,
      )
    }
    // One paragraph per line, as printed.
    prose(data.at("officers", default: ()).join("\n\n", default: none))
    prose(data.at("description", default: none))
    for s in data.at("sections", default: ()) {
      retained-text(s.at("retained", default: false), {
        if "label" in s { label-block(s.label) }
        prose(s.at("description", default: none))
        if "table" in s { titled-table(s.table) }
        if "benefits" in s {
          table(
            columns: (25%, 75%),
            fill: header-fill,
            table.header(
              repeat: true,
              strong[Tier], strong[Benefits],
            ),
            ..s
              .benefits
              .map(row => {
                let r = row.at("retained", default: false)
                (
                  retained-text(r, {
                    strong(row.tier)
                    if "requirement" in row {
                      linebreak()
                      row.requirement
                    }
                  }),
                  retained-text(r, prose(row.benefits)),
                )
              })
              .flatten(),
          )
        }
        // A power is inline, or the root-relative path of another book's
        // power file (shared content).
        for p in s.at("powers", default: ()) {
          if type(p) == str {
            shared-from(p, after: 1)
            p = yaml(p)
          }
          power-entry(p, heading-level: heading-level + 1)
        }
      })
    }
  })
}
