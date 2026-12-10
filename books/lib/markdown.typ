// The one place the cmarker package version is pinned. Render prose from data
// files with `prose`, not with the package directly.
#import "@preview/cmarker:0.1.10"
#import "refs.typ": md-link

// Render a Markdown prose field (a description, a note, ability text).
// Data files are plain text plus Markdown: no raw Typst, no smart quotes (the
// text keeps the quotes it was written with), no headings that retitle the PDF.
// `none` renders as nothing. A link to "#<target>" is a reference (refs.typ).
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
  )
}
