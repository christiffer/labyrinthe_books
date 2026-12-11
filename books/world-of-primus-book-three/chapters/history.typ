#import "/books/lib/markdown.typ": prose

// The chapter's headings are in its Markdown: a grey banner heading in the source is #.
// One part per conversion chunk (#113), in the source's order.
#prose(read("../text/history/1.md"))
#prose(read("../text/history/2.md"))
#prose(read("../text/history/3.md"))
#prose(read("../text/history/4.md"))
#prose(read("../text/history/5.md"))
