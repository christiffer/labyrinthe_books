// The one place the cmarker package version is pinned. Render prose from data
// files with `prose`, not with the package directly.
#import "@preview/cmarker:0.1.10"

// Render a Markdown prose field (a description, a note, ability text).
// Data files are plain text plus Markdown: no raw Typst, no smart quotes (the
// text keeps the quotes it was written with), no headings that retitle the PDF.
// `none` renders as nothing.
#let prose(text) = if text == none { none } else {
  cmarker.render(
    text,
    smart-punctuation: false,
    raw-typst: false,
    set-document-title: false,
    heading-labels: none,
  )
}
