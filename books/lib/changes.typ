// Change highlighting, for the "changes since <version>" PDF.
//
// scripts/changes.sh marks the sources (via scripts/changes.py): deleted text
// is wrapped in U+E001 … U+E002 and inserted text in U+E003 … U+E004. These
// rules turn the marks into coloured text (theme.typ's `change-colour`, blue),
// struck through when deleted, and leave a
// `<change>` marker for the margin bars and the list of changed pages. An
// ordinary build has no marks, so none of this applies to it.

#let deleted = regex("\u{e001}[^\u{e002}]*\u{e002}")
#let inserted = regex("\u{e003}[^\u{e004}]*\u{e004}")
#import "theme.typ": change-colour

#let unmark(s) = s.replace(regex("[\u{e001}-\u{e004}]"), "")

// Render marked text. `track: false` for copies of the book's text (the table
// of contents, the index), so a change gets one bar, where it is.
#let show-changes(body, track: true) = {
  let tracker = if track { [#metadata("change")<change>] }
  show deleted: it => {
    tracker
    text(fill: change-colour, strike(unmark(it.text)))
  }
  show inserted: it => {
    tracker
    text(fill: change-colour, unmark(it.text))
  }
  body
}

// A bar in the left margin beside each change on the current page. For
// the page's `foreground`.
#let change-bars() = context {
  let page = here().page()
  for m in query(<change>) {
    let pos = m.location().position()
    if pos.page == page {
      // A marker's position is on its line's baseline.
      place(top + left, dx: 1.4cm, dy: pos.y - 10pt, rect(
        width: 2.5pt,
        height: 13pt,
        fill: change-colour,
      ))
    }
  }
}

// The page after the cover: what this edition is, how changes are shown and
// the pages that have them (each a link).
#let changes-summary(base) = {
  align(center, text(17pt, weight: "bold", fill: change-colour)[
    Changes since #base
  ])
  v(1em)
  [This edition shows every change to the rules text since *#base*.
    #text(fill: change-colour)[Added text is blue.]
    #text(fill: change-colour, strike[Removed text is struck through.])
    A #box(rect(width: 2.5pt, height: 0.9em, fill: change-colour)) bar in
    the left margin marks each line with a change.]
  v(1em)
  context {
    let pages = ()
    for m in query(<change>) {
      let loc = m.location()
      let n = counter(page).at(loc).first()
      if pages.len() == 0 or pages.last().at(0) != n { pages.push((n, loc)) }
    }
    if pages.len() == 0 [No rules text has changed.] else [
      *Pages with changes (#pages.len()):*
      #pages.map(((n, loc)) => link(loc, str(n))).join(", ").
    ]
  }
}
