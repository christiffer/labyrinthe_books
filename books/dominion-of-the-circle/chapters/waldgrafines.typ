#import "/books/lib/markdown.typ": prose

// The chapter's headings are in its Markdown: a heading in capitals in the source's contents is #.
// One part per conversion chunk (#46), in the source's order.
#prose(read("../text/waldgrafines/1.md"))
#prose(read("../text/waldgrafines/2.md"))
