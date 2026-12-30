#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

// The chapter's headings are in its Markdown: a grey banner heading in the source is #.
// Each appendix's table follows its prose, as in the source.
#prose(read("../text/appendices/a.md"))

#prose(read("../text/appendices/b.md"))

#titled-table(yaml("../data/appendices/emperors.yaml"))

#prose(read("../text/appendices/c.md"))

#titled-table(yaml("../data/appendices/kami.yaml"))

#prose(read("../text/appendices/d.md"))
