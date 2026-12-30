// The web site: every book as HTML pages, built from the same book.yaml,
// chapters, data and components as the PDFs. Typst's bundle export writes the
// pages and assets (scripts/site.sh runs it; `devbox run site`).
//
//   index.html                  the books
//   <book>/index.html           a book's cover, edition and chapters
//   <book>/<chapter>.html       one chapter
//   ref.html                    where the PDFs' references to other books go:
//                               it sends the reader on to the target's page
//   style.css, <book>/cover.*   assets
//   labyrinthe.jpeg             the logo (sidebar, landing page, favicon)
//   theme.css, fonts/*          the theme's fonts and colours (theme.typ)
//
// Inputs (--input): `books` (comma-separated folder names under books/, as
// Typst can't list directories), `version` and `date` (the edition), and
// `pdfs` ("1" when scripts/site.sh puts each book's PDF in the site, at
// <book>/<book>-<version>.pdf). The book's "index" chapter is left out: the
// site has full-text search (Pagefind) instead.
//
// Web assets (#172): scripts/site.sh shrinks what this writes at full size.
// With `cover-widths` (e.g. "300,600,900") it makes cover-<width>.webp from
// each raster cover, and the pages pick one by its displayed width (srcset);
// with `woff2` ("1") it makes fonts/*.woff2 from the TTFs, and theme.css
// names those. Without them (`devbox run site --watch`) the originals serve.
//
// Rules in chat (#509): with `chat-url` (the chat server's address) the site
// has chat.html, which says how to connect a chat assistant to the books
// (books/lib/site/chat.md), linked from the sidebar and the landing page.
// Without it, as in a local build or a fork, there is no such page. Its label
// and flag (`chat` on site-page) are apart from the books', so no book's name
// can clash with them, and search leaves it out: it isn't rules.
#import "/books/lib/book.typ": load-book
#import "/books/lib/markdown.typ": prose
#import "/books/lib/theme.typ": accent, theme-css, web-fonts

#let site-title = "Labyrinthe Rulebooks"

// Labels for the pages, so links between them resolve to relative paths.
#let home-label = label("page:home")
#let chat-label = label("site:chat")
#let book-label(b) = label("page:" + b.name)
#let chapter-label(b, c) = label("page:" + b.name + ":" + c.name)
// Markers around a chapter's body, for the sidebar to find its sections.
#let chapter-start(b, c) = label("start:" + b.name + ":" + c.name)
#let chapter-end(b, c) = label("end:" + b.name + ":" + c.name)

// A chapter's contents (#111, #172): its level-2 headings, each a link to
// the heading, with its level-3 headings under it in a list that opens and
// closes (<details>), as the PDF's table of contents goes three levels deep.
// The sidebar shows it under the current chapter, and on a narrow screen,
// where the sidebar is behind the menu, it opens the chapter too (`box`).
// Nothing for a chapter without sections.
#let sections(b, c, box: false) = context {
  let found = query(
    selector(heading).after(chapter-start(b, c)).before(chapter-end(b, c)),
  ).filter(h => h.level in (2, 3))
  // Level-3 headings go under the level-2 heading before them.
  let groups = ()
  for h in found {
    if h.level == 3 and groups.len() > 0 {
      groups.last().subs.push(h)
    } else { groups.push((head: h, subs: ())) }
  }
  let entry(h) = link(h.location(), h.body)
  let item((head, subs)) = html.elem("li", if subs.len() == 0 {
    entry(head)
  } else {
    html.elem("details", {
      html.elem("summary", entry(head))
      html.elem("ul", subs.map(h => html.elem("li", entry(h))).join())
    })
  })
  let list = html.elem(
    "ul",
    attrs: (class: "sections"),
    groups.map(item).join(),
  )
  if groups.len() == 0 {} else if box {
    html.elem("details", attrs: (class: "contents", data-pagefind-ignore: ""), {
      html.elem("summary")[Contents]
      list
    })
  } else { list }
}

// A chapter's title: its first level-1 heading.
#let chapter-title(body) = {
  let found = none
  let todo = (body,)
  while found == none and todo.len() > 0 {
    let it = todo.remove(0)
    if (
      it.func() == heading
        and it.at("level", default: auto) == auto
        and it.depth == 1
    ) {
      found = it.body
    } else if it.has("children") {
      todo = it.children + todo
    } else if it.has("child") {
      todo.insert(0, it.child)
    }
  }
  assert(found != none, message: "a chapter has no level-1 heading")
  found
}

// The chapters the site shows (all but the index), with their titles. A book
// in `books` has them as `pages`.
#let site-chapters(b) = {
  b
    .chapters
    .filter(c => c.name != "index")
    .map(c => (..c, title: chapter-title(c.body)))
}

#let books = (
  sys
    .inputs
    .at("books", default: "")
    .split(",")
    .filter(b => b != "")
    .map(load-book)
    .map(b => (..b, pages: site-chapters(b)))
)
// The books in their groups (#490), as `books/_order.yaml` gives them: each
// group's name and its books (from `books`, in order). A group none of whose
// books is in `books` is left out.
#let groups = (
  yaml("/books/_order.yaml")
    .map(g => (
      name: g.group,
      books: g
        .books
        .map(n => books.find(b => b.name == n))
        .filter(b => b != none),
    ))
    .filter(g => g.books.len() > 0)
)
#let version = sys.inputs.at("version", default: "0.0.1")
#let date = sys.inputs.at("date", default: "Jan 0000")
#let pdfs = sys.inputs.at("pdfs", default: "0") == "1"
#let cover-widths = (
  sys.inputs.at("cover-widths", default: "").split(",").filter(w => w != "")
)
#let woff2 = sys.inputs.at("woff2", default: "0") == "1"
#let chat-url = sys.inputs.at("chat-url", default: "")
#assert(
  books.len() > 0,
  message: "no books: pass --input books=<book>,<book>,…",
)
#for b in books {
  assert(
    groups.any(g => g.books.any(x => x.name == b.name)),
    message: b.name + " is in no group of books/_order.yaml",
  )
}

#let pdf-path(b) = b.name + "-" + version + ".pdf"

// HTML export drops layout it can't express (with a warning) and its content
// with it. On the site, alignment and columns are left to the stylesheet, page
// breaks go, and a grid becomes a CSS grid with columns in the same proportions
// (a 20% column is 20fr, so the gaps fit). A list numbered "a)" keeps its
// letters, which plain HTML export would turn into 1, 2, 3. A table goes in a
// <div class="table-wrap">, which scrolls one too wide for the screen, so the
// table itself can be as wide as the text.
#let site-rules(body) = {
  show align: it => it.body
  show columns: it => it.body
  show pagebreak: none
  show table: it => context if target() == "html" {
    html.elem("div", attrs: (class: "table-wrap"), it)
  } else { it }
  show enum.where(numbering: "a)"): it => html.elem(
    "ol",
    attrs: (type: "a", class: "paren"),
    it.children.map(item => html.elem("li", item.body)).join(),
  )
  show grid: it => {
    let track(c) = if type(c) == fraction { repr(c) } else if (
      type(c) == relative and c.length == 0pt
    ) { "minmax(0, " + str(c.ratio / 1%) + "fr)" } else if type(c) == ratio {
      "minmax(0, " + str(c / 1%) + "fr)"
    } else { "auto" }
    let cols = if type(it.columns) == int { ("1fr",) * it.columns } else {
      it.columns.map(track)
    }
    html.elem(
      "div",
      attrs: (class: "grid", style: "grid-template-columns: " + cols.join(" ")),
      it.children.map(cell => html.elem("div", cell.body)).join(),
    )
  }
  body
}

// An HTML element; attributes that are `none` are left out.
#let attrs-of(args) = {
  let d = (:)
  for (k, v) in args.named() { if v != none { d.insert(k, v) } }
  d
}
#let el(tag, ..args, body) = html.elem(tag, attrs: attrs-of(args), body)
#let void(tag, ..args) = html.elem(tag, attrs: attrs-of(args))

// The brand, as the PDF covers print it: the logo, then "Labyrinthe" in the
// display face and "Rulebooks" in red capitals (site.css styles them).
#let brand(root) = [
  #void("img", src: root + "labyrinthe.jpeg", alt: "", class: "logo")
  #el("span", class: "wordmark")[Labyrinthe]
  #el("span", class: "subtitle")[Rulebooks]
]

// The sidebar: every book under its group's name, the current one's chapters,
// the current chapter's sections, search and the edition. `chat`: this is the
// chat page.
#let sidebar(current-book, current-chapter, root, chat: false) = el(
  "nav",
  class: "sidebar",
  aria-label: "Books",
)[
  #el("p", class: "site-title", link(home-label, brand(root)))
  #el("div", id: "search")[]
  #el(
    "ul",
    class: "groups",
    groups
      .map(g => el("li", class: "group", {
        el("span", class: "group-name", g.name)
        el(
          "ul",
          class: "books",
          g
            .books
            .map(b => el(
              "li",
              class: if b.name == current-book { "book current" } else {
                "book"
              },
              {
                el(
                  "span",
                  class: if b.name == current-book and current-chapter == none {
                    "here"
                  } else { none },
                  link(book-label(b), b.title),
                )
                if b.name == current-book {
                  el(
                    "ul",
                    class: "chapters",
                    b
                      .pages
                      .map(c => if c.name == current-chapter {
                        el("li", class: "here", {
                          link(chapter-label(b, c), c.title)
                          sections(b, c)
                        })
                      } else { el("li", link(chapter-label(b, c), c.title)) })
                      .join(),
                  )
                }
              },
            ))
            .join(),
        )
      }))
      .join(),
  )
  #if chat-url != "" {
    el(
      "p",
      class: if chat { "chat-link here" } else { "chat-link" },
      link(chat-label)[Ask your chat assistant],
    )
  }
  #el(
    "p",
    class: "edition",
  )[Edition #version \ #date \ © The Labyrinthe Club Ltd.]
]

// A page: <head> with the stylesheet and search, the sidebar, and `body` as
// the main pane. `root` is the relative path back to the site root. `chat`:
// the chat page, which search leaves out (no data-pagefind-body).
#let site-page(
  path,
  title: none,
  root: "",
  book: none,
  chapter: none,
  chat: false,
  body,
) = document(path)[
  #el("html", lang: "en-GB")[
    #el("head")[
      #void("meta", charset: "utf-8")
      #void(
        "meta",
        name: "viewport",
        content: "width=device-width, initial-scale=1",
      )
      #el("title", if title == none { site-title } else [#title · #site-title])
      #void("meta", name: "theme-color", content: accent.to-hex())
      #void("link", rel: "icon", href: root + "labyrinthe.jpeg")
      #void("link", rel: "stylesheet", href: root + "theme.css")
      #void("link", rel: "stylesheet", href: root + "style.css")
      #void("link", rel: "stylesheet", href: root + "pagefind/pagefind-ui.css")
      #el("script", src: root + "pagefind/pagefind-ui.js", defer: "")[]
      #el(
        "script",
        "window.addEventListener('DOMContentLoaded', () => { if (window.PagefindUI) new PagefindUI({ element: '#search', showSubResults: true, showImages: false }); });",
      )
    ]
    #el("body")[
      #void("input", type: "checkbox", id: "menu", class: "menu-toggle")
      #el("header", class: "topbar")[
        #html.elem("label", attrs: ("for": "menu", class: "menu-button"))[Menu]
        #el("span", class: "topbar-title", link(home-label, brand(root)))
      ]
      #sidebar(book, chapter, root, chat: chat)
      #el("main", ..if not chat { (data-pagefind-body: "") })[
        #el("div", class: "page")[#site-rules(body)]
      ]
    ]
  ]
]

#let cover-path(b) = b.name + "/cover." + b.cover.split(".").last()

// A book's cover as an <img>: `src` is its path from the page, and `sizes` its
// displayed width. A raster cover offers its WebP copies (cover-widths above)
// for the browser to pick from; an SVG scales as it is.
#let cover-img(b, src, sizes, ..attrs) = {
  let raster = not b.cover.ends-with(".svg") and cover-widths.len() > 0
  let dir = src.slice(0, src.len() - src.split("/").last().len())
  if raster {
    let srcset = cover-widths.map(w => dir + "cover-" + w + ".webp " + w + "w")
    void(
      "img",
      src: dir + "cover-" + cover-widths.last() + ".webp",
      srcset: srcset.join(", "),
      sizes: sizes,
      ..attrs,
    )
  } else { void("img", src: src, ..attrs) }
}

// The landing page: the brand, as on a book's cover, then every book's cover,
// under its group's name.
#site-page("index.html", root: "")[
  #el("div", class: "hero")[
    #void("img", src: "labyrinthe.jpeg", alt: "", class: "logo")
    = Labyrinthe
    #el("p", class: "subtitle")[Rulebooks]
    #el("p", class: "edition")[Edition #version · #date]
  ]
  #if chat-url != "" {
    el("p", class: "chat-intro", data-pagefind-ignore: "")[
      Questions about the rules?
      #link(chat-label)[Ask your chat assistant]: it looks them up in these books.
    ]
  }
  #for g in groups [
    == #g.name
    #el(
      "ul",
      class: "covers",
      g
        .books
        .map(b => el("li", link(book-label(b), {
          cover-img(
            b,
            cover-path(b),
            "(max-width: 30rem) 100vw, 14rem",
            alt: "",
            loading: "lazy",
          )
          el("span", b.title)
        })))
        .join(),
    )
  ]
] #home-label

#for b in books {
  asset(cover-path(b), read(b.cover, encoding: none))
  let cs = b.pages

  // The book's front page.
  [#site-page(
      b.name + "/index.html",
      title: b.title,
      root: "../",
      book: b.name,
    )[
      = #b.title
      #el("p", class: "edition")[Edition #version · #date]
      #if pdfs { el("a", href: pdf-path(b), class: "pdf")[Download the PDF] }
      #cover-img(
        b,
        cover-path(b).split("/").last(),
        "(max-width: 30rem) 100vw, 28rem",
        alt: "Cover of " + b.title,
        class: "cover",
      )
      == Chapters
      #enum(..cs.map(c => link(chapter-label(b, c), c.title)))
    ] #book-label(b)]

  for (i, c) in cs.enumerate() {
    [#site-page(
        b.name + "/" + c.name + ".html",
        title: c.title,
        root: "../",
        book: b.name,
        chapter: c.name,
      )[
        #metadata(none)#chapter-start(b, c)
        // The narrow-screen contents, under the chapter's title (its first
        // level-1 heading).
        #show heading.where(level: 1): it => {
          it
          context {
            let first = query(
              selector(heading.where(level: 1)).after(chapter-start(b, c)),
            ).first()
            if first.location() == it.location() { sections(b, c, box: true) }
          }
        }
        #c.body
        #metadata(none)#chapter-end(b, c)
        #el(
          "nav",
          class: "pager",
          aria-label: "Chapters",
          data-pagefind-ignore: "",
        )[
          #if i > 0 {
            let p = cs.at(i - 1)
            el("span", class: "prev", link(chapter-label(b, p))[← #p.title])
          }
          #if i + 1 < cs.len() {
            let n = cs.at(i + 1)
            el("span", class: "next", link(chapter-label(b, n))[#n.title →])
          }
        ]
      ] #chapter-label(b, c)]
  }
}

// Where a PDF's reference to another book goes (xref in refs.typ):
// ref.html#<book>:<slug> opens the page the target is on, at the target. The
// PDF can't name the page itself, as it doesn't know the other book's chapters.
// A target this edition doesn't have opens its book, or else the front page.
#let ref-script = (
  "const go = () => {"
    + "const [book, slug] = decodeURIComponent(location.hash.slice(1)).split(':');"
    + "const pages = Object.keys(targets).filter(p => p.startsWith(book + '/'));"
    + "const page = pages.find(p => targets[p].includes(slug));"
    + "location.replace(page ? page + '.html#' + slug : book && pages.length ? book + '/index.html' : 'index.html');"
    + "}; go();"
)
#site-page("ref.html", title: "Finding the rule", root: "", chat: true)[
  = Finding the rule
  If this page doesn't move on by itself, look for the rule in
  #link(home-label)[the books].
  #context {
    let pages = (:)
    let page = none
    for m in query(metadata) {
      let v = m.value
      if type(v) != dictionary { continue }
      if "chapter" in v and "book" in v {
        page = v.book + "/" + v.chapter
      } else if "anchor" in v and page != none {
        let slugs = pages.at(page, default: ())
        if v.anchor not in slugs { pages.insert(page, slugs + (v.anchor,)) }
      }
    }
    el(
      "script",
      "const targets = " + json.encode(pages, pretty: false) + ";" + ref-script,
    )
  }
]

#asset("style.css", read("/books/lib/site.css"))
#asset("theme.css", theme-css(woff2: woff2))
#asset("labyrinthe.jpeg", read(
  "/books/lib/assets/labyrinthe.jpeg",
  encoding: none,
))
#for (_, file, ..) in web-fonts {
  asset("fonts/" + file, read("/books/lib/fonts/" + file, encoding: none))
}

// How to connect a chat assistant (Rules in chat, #509), when there is a server.
#let copy-script = (
  "const a = document.getElementById('chat-url'), s = document.getElementById('chat-copied');"
    + "const say = t => { s.textContent = t; clearTimeout(s.timer); s.timer = setTimeout(() => { s.textContent = ''; }, 3000); };"
    + "const select = () => { const r = document.createRange(); r.selectNodeContents(a); const w = getSelection(); w.removeAllRanges(); w.addRange(r); say('Selected: press Ctrl+C or Cmd+C to copy'); };"
    + "if (navigator.clipboard) navigator.clipboard.writeText(a.textContent).then(() => say('Copied'), select); else select();"
)
#if chat-url != "" [
  #site-page(
    "chat.html",
    title: "Ask your chat assistant",
    root: "",
    chat: true,
  )[
    = Ask your chat assistant
    #el("div", class: "chat-url")[
      #el("code", id: "chat-url", chat-url)
      #el(
        "button",
        type: "button",
        class: "copy",
        // Copies the address, or where it can't (the clipboard needs https)
        // selects it for the reader to copy, and says which in the status.
        onclick: copy-script,
      )[Copy]
      #el("span", id: "chat-copied", class: "copied", aria-live: "polite")[]
    ]
    #prose(read("/books/lib/site/chat.md").replace("{{CHAT_URL}}", chat-url))
    // Suggestions (#563): with contributing switched on (`suggest-url`, the
    // contribute mode's suggest page), its MCP address beside it.
    #let suggest = sys.inputs.at("suggest-url", default: "")
    #if suggest.contains("/contribute/suggest") {
      prose(
        read("/books/lib/site/chat-contribute.md").replace(
          "{{CONTRIBUTE_URL}}",
          suggest.split("/contribute/suggest").first() + "/contribute/mcp",
        ),
      )
    }
  ] #chat-label
]
