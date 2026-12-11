// The one place the cmarker package version is pinned. Render prose from data
// files with `prose`, not with the package directly.
#import "@preview/cmarker:0.1.10"
#import "refs.typ": md-link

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
// `<glyph>` is a glyph in a book font (above).
// `h1-level` is the heading level a Markdown `#` becomes (cmarker's option): an
// entry rendered at heading level n passes n - 1, so its `###` sub-headings
// sit one level below it.
#let prose(text, h1-level: 1) = if text == none { none } else {
  cmarker.render(
    text,
    h1-level: h1-level,
    smart-punctuation: false,
    raw-typst: false,
    set-document-title: false,
    heading-labels: none,
    scope: (link: md-link),
    html: (glyph: glyph),
  )
}
