// The one place the cmarker package version is pinned. Render prose from data
// files with `prose`, not with the package directly.
#import "@preview/cmarker:0.1.10"
#import "refs.typ": md-link, shared-from

// `<glyph font="Spirit Runes">F</glyph>` in Markdown: its text typed in one of
// the fonts the build ships (books/lib/fonts/), e.g. a rune in a description.
// `shape="triangle"` draws it inside a triangle (Rune of Power's runes). The
// web site can't use a book's fonts, so it shows the glyph as an SVG image.
#let glyph(attrs, body) = {
  let g = text(font: attrs.font, size: 20pt, fallback: false, body)
  let shown = if attrs.at("shape", default: none) == "triangle" {
    box(width: 1.7cm, height: 1.5cm, {
      place(polygon(
        stroke: 1.5pt,
        (0cm, 1.5cm),
        (0.85cm, 0cm),
        (1.7cm, 1.5cm),
      ))
      place(center + bottom, dy: -0.12cm, g)
    })
  } else { g }
  context if target() == "html" { html.frame(shown) } else { shown }
}

// Render a Markdown prose field (a description, a note, ability text).
// Data files are plain text plus Markdown: no raw Typst, no smart quotes (the
// text keeps the quotes it was written with), no headings that retitle the PDF.
// `none` renders as nothing. A link to "#<target>" is a reference (refs.typ).
// `<glyph>` is a glyph in a book font (above), and `<!-- include: … -->` another
// file's text (below).
// `h1-level` is the heading level a Markdown `#` becomes (cmarker's option): an
// entry rendered at heading level n passes n - 1, so its `###` sub-headings
// sit one level below it.
// Shared content (#161) in a prose field: a line
// `<!-- include: /books/<book>/text/….md -->` is replaced by that file's text,
// and `<!-- include: /books/<book>/data/….yaml#<field> -->` by that field of a
// data file (e.g. another book's post-8th ability's description).
#let include-marker = regex("<!-- include: (/books/\S+?)(?:#([\w-]+))? -->")
#let expand-includes(text) = text.replace(include-marker, m => {
  let (path, field) = m.captures
  if field == none { read(path).trim(at: end) } else { yaml(path).at(field) }
})

// Each include, marked for the rules index (shared-from) as part of the
// entry the text is in, or of the nth heading in the text before it.
#let heading-line = regex("(?m)^(#{1,6} |<h[1-6][ >])")
#let mark-includes(text) = {
  let headings = 0
  let at = 0
  for m in text.matches(include-marker) {
    headings += text.slice(at, m.start).matches(heading-line).len()
    at = m.end
    let (path, field) = m.captures
    shared-from(
      if field == none { path } else { path + "#" + field },
      after: headings,
    )
    // The included text's own headings come before the next include.
    let included = if field == none { read(path) } else {
      yaml(path).at(field)
    }
    if type(included) == str {
      headings += included.matches(heading-line).len()
    }
  }
}

#let prose(text, h1-level: 1) = if text == none { none } else {
  mark-includes(text)
  cmarker.render(
    expand-includes(text),
    h1-level: h1-level,
    smart-punctuation: false,
    raw-typst: false,
    set-document-title: false,
    heading-labels: none,
    scope: (link: md-link),
    html: (glyph: glyph),
  )
}

// Another file's text (a root-relative path), or a field of a data file, as
// prose: shared content (#161), marked for the rules index (shared-from).
#let prose-from(path, field: none, ..args) = {
  shared-from(if field == none { path } else { path + "#" + field })
  prose(if field == none { read(path) } else { yaml(path).at(field) }, ..args)
}
