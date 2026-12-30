#import "/books/lib/markdown.typ": prose

// The chapter's headings are in its Markdown. Background only: the rules are
// superseded by the other rulebooks, which each section points at (#46).
// One part per conversion chunk, in the source's order.
#prose(read("../text/rules/1.md"))
#prose(read("../text/rules/2.md"))
#prose(read("../text/rules/3.md"))
