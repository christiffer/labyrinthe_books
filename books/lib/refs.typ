// References to a section or an entry, in the same book or in another (#36).
//
// Every heading in a book, and every entry that isn't one (a power or ability
// in a table), gets an anchor: a label "<book>:<slug>", where <book> is the
// book's folder name and <slug> is the title in lower case, with each run of
// other characters than letters and digits a hyphen:
//   "Stackable Glyphs" in wizards-grimoire   wizards-grimoire:stackable-glyphs
//   "+3 Skill Levels" in at-the-sharp-end    at-the-sharp-end:3-skill-levels
// An index entry's "!" (a sub-entry) is a hyphen too: "Immunity!Repel Evil" is
// immunity-repel-evil.
//
// Write a reference in Markdown prose as a link to "#<slug>" (in the same
// book) or "#<book>:<slug>" (in another):
//   (see [*Stackable Glyphs*](#stackable-glyphs))
//   [Rovfugr](#en-garde:rovfugr) (detailed in En-Garde)
// and in a chapter as `#xref("<slug>")[text]`. The reference prints its text
// as written, as a link to the target when the target is in the document: the
// same book in a PDF, any book on the web site. In a PDF it is followed by the
// target's page: "see Stackable Glyphs (p. 23)". A reference to another book in
// a PDF links to the target on the web site (`site-url`). To a book not in this
// repository yet, it is the plain text, and becomes a link once the target is
// there. A reference to a book that is in the
// document but has no such target is an error, so a typo or a renamed heading
// fails the build. Two targets with the same slug in one book can't be
// referenced until one gets a slug of its own: an `id` in its data
// (anchor-id). `devbox run targets <book>` lists a book's slugs.
#import "changes.typ": deleted

// The book being rendered, set at the start of each chapter by load-book().
#let current-book = state("refs-book", none)

// Suggestions (#564): the suggest page's address (scripts/site.sh, from
// $SUGGEST_URL). With it, each target on the site has a "Suggest an edit"
// link to `<suggest-url>?ref=<book>:<id>&edition=<version>`; without it (the
// PDFs, a local build, a fork), none. The edition lets the suggest page tell
// when the site and the server are on different editions, since a `<slug>~n`
// id counts the targets before it.
#let suggest-url = sys.inputs.at("suggest-url", default: "")
#let suggest-edition = sys.inputs.at("version", default: "")

// The web site's address (scripts/env.sh, from $SITE_URL), with a slash at the
// end: a PDF's references to other books go to its ref.html, which knows the
// page each target is on (books/site.typ), so a link outlives a chapter being
// renamed. Without it they are plain text.
#let site-url = sys.inputs.at("site-url", default: "")

// The plain text of content (a title), with changes-PDF marks dropped: deleted
// text goes, inserted text stays.
#let plain(it) = {
  let s = if type(it) == str { it } else if it == none { "" } else if (
    it.has("text")
  ) { it.text } else if it.has("children") {
    it.children.map(plain).join()
  } else if it.has("body") { plain(it.body) } else if it.has("child") {
    plain(it.child)
  } else if it.func() == smartquote { "'" } else if it.func() == [ ].func() {
    " "
  } else { "" }
  if s == none { "" } else {
    s.replace(deleted, "").replace(regex("[\u{e001}-\u{e004}]"), "")
  }
}

// A title as an anchor's slug: "Summon Elemental 'Child'" is
// summon-elemental-child.
#let slug(title) = (
  lower(plain(title)).replace(regex("[^\p{L}\p{N}]+"), "-").trim("-")
)

// The label of a target: "<slug>" in the current book, or "<book>:<slug>".
#let target-label(book, target) = label(
  if target.contains(":") { target } else { book + ":" + target },
)

// An invisible anchor for `title` in `book`, to put just before it.
// `kind` says what the target is, for the rules index (#504): "heading", or
// the kind of entry a component rendered ("class", "power", …). On the site
// the anchor is also an empty element with the slug as its id, so a link to
// a section survives a rebuild (Typst's own "loc-n" ids don't). The nth
// target of a slug the book uses more than once gets the id "<slug>~n", so
// every id is unique. `alias: true` marks an entry's own `id`, placed after
// its heading (anchor-id): the rules index adds it to that heading's entry.
// `suggest: false` leaves out the "Suggest an edit" link, for the title of a
// heading whose own label carries it, so a heading has one link; `name` is
// the title the link names, when `title` is a label.
// `second: true` (an alias, a heading's label) marks a target that isn't the
// first of its entry, for shared-from's count.
#let anchor-in(
  book,
  title,
  kind: "heading",
  alias: false,
  suggest: true,
  name: none,
  second: false,
) = {
  let s = slug(title)
  if s != "" {
    let l = label(book + ":" + s)
    [#metadata((anchor: s, kind: kind, second: alias or second))#l]
    context if target() == "html" {
      let n = query(selector(l).before(here())).len()
      let id = if n > 1 { s + "~" + str(n) } else { s }
      html.elem(
        "div",
        attrs: (id: id, class: if alias { "anchor alias" } else { "anchor" }),
        // Suggestions (#564): with `suggest-url`, a link to suggest an edit
        // to the target. Inside the anchor, which the rules index skips, and
        // left out of search.
        // Its accessible name says which passage, since every link reads
        // the same.
        if suggest-url != "" and suggest and not alias {
          let sep = if suggest-url.contains("?") { "&" } else { "?" }
          let name = plain(if name == none { title } else { name })
          html.elem("a", attrs: (
            class: "suggest",
            href: suggest-url
              + sep
              + "ref="
              + book
              + ":"
              + id
              + "&edition="
              + suggest-edition,
            rel: "nofollow",
            "aria-label": "Suggest an edit to " + name,
            "data-pagefind-ignore": "",
          ))[Suggest an edit]
        },
      )
    }
  }
}

// An anchor for an entry that isn't a heading, in the current book.
#let anchor(title, kind: "heading", alias: false) = context anchor-in(
  current-book.get(),
  title,
  kind: kind,
  alias: alias,
)

// An entry's own target, from its data's `id` (a slug), for an entry whose
// title another target in the book shares: two spells called Tell Strength
// (`id: bronze-tell-strength`). Nothing if the entry has no `id`.
#let anchor-id(data, kind: "heading") = if "id" in data {
  anchor(data.id, kind: kind, alias: true)
}

// The kinds of entry a component's heading can be, given as the heading's
// supplement: `heading(level: 2, supplement: [power])[…]`.
#let entry-kinds = (
  "class",
  "race",
  "race-table",
  "status",
  "power",
  "feature",
  "levelled",
  "stat",
  "guild",
  "table",
)

// A heading's kind: its supplement when that is one of entry-kinds.
#let heading-kind(it) = {
  let k = if it.supplement == none or it.supplement == auto { "" } else {
    plain(it.supplement)
  }
  if k in entry-kinds { k } else { "heading" }
}

// A book's chapter: every heading in it gets an anchor, and the book is
// marked as present, for xref(). load-book() wraps each chapter in this.
// In a PDF the anchor follows the heading, which keeps with what follows it
// (an anchor before it could be left at the foot of the previous page); on
// the site it precedes it, so a link scrolls to the heading.
// A heading with a label of its own (a Typst `== Cold Rage <monk-cold-rage>`,
// or `<h3 id="monk-cold-rage">Cold Rage</h3>` in Markdown) is a target under
// that slug too, for a title another target in the book shares.
#let book-chapter(book, body, chapter: none) = {
  show heading: it => {
    let anchors = {
      let kind = heading-kind(it)
      anchor-in(book, it.body, kind: kind, suggest: not it.has("label"))
      if it.has("label") {
        anchor-in(book, str(it.label), kind: kind, name: it.body, second: true)
      }
    }
    context if target() == "html" [#anchors#it] else [#it#anchors]
  }
  [#current-book.update(book)#metadata((book: book, chapter: chapter))#label(
      "book:" + book,
    )]
  body
}

// Shared content (#161) for the rules index (#555): the file at `path`
// (root-relative, "/books/<book>/…", with "#<field>" for a field of a data
// file) is printed here. It marks the entry it is in (`after: 0`: text
// included into an entry), or the nth entry that starts after it (`after: 1`:
// a whole entry rendered from the file, such as another book's power), so
// that the index can list every book that prints the file. Text that starts
// with a heading is that heading's entry: one further on (unless `heading:
// false` says the heading isn't printed). `probe`, the start
// of the included text, lets it find the owner's own entry (the path's book).
// Invisible: it changes nothing in a PDF or on the site.
#let shared-from(path, after: 0, heading: true) = {
  let (file, ..field) = path.split("#")
  let probe = if field.len() > 0 {
    let v = yaml(file).at(field.first(), default: none)
    if type(v) == str { v } else { none }
  } else if file.ends-with(".md") { read(file) } else { none }
  if probe != none {
    let cs = probe.clusters()
    probe = cs.slice(0, calc.min(400, cs.len())).join()
    if heading and probe.trim().starts-with(regex("#{1,6} |<h[1-6][ >]")) {
      after += 1
    }
  }
  metadata((shared: path, after: after, probe: probe))
}

// A reference to `target` ("<slug>" or "<book>:<slug>"), printing `body`.
#let xref(target, body) = context {
  let target = plain(target)
  let book = if target.contains(":") { target.split(":").first() } else {
    current-book.get()
  }
  let l = target-label(current-book.get(), target)
  let found = query(l)
  if found.len() > 1 {
    panic("two targets are labelled \"" + str(l) + "\": rename one")
  } else if found.len() == 1 {
    link(l, body)
    // A printed copy can't follow a link: the PDF gives the target's page.
    if std.target() != "html" {
      let page = counter(page).at(found.first().location())
      [ #link(l)[(p.~#numbering("1", ..page))]]
    }
  } else if (
    query(label("book:" + book)).len() > 0
      and sys.inputs.at("changes", default: none) == none
  ) {
    panic("no target \"" + str(l) + "\" for a reference")
  } else if (
    site-url != ""
      and std.target() != "html"
      and query(label("book:" + book)).len() == 0
      and yaml("/books/_order.yaml").any(g => book in g.books)
  ) {
    link(site-url + "ref.html#" + str(l), body)
  } else { body }
}

// Markdown links: "#…" is a reference, anything else a link. For prose()'s
// cmarker scope (cmarker turns "#target" into a label).
#let md-link(dest, body) = if type(dest) == label {
  xref(str(dest), body)
} else { link(dest, body) }
