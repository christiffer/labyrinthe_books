# Divine Guidance

Transcribed from `Divine Guidance/Divine Guidance.pdf` (#45). The book's layout is described in [`books/README.md`](../README.md).

- `assets/cover.typ`: the cover, the source's title page set in type (it has no cover art), rendered to `assets/cover.svg` by `scripts/typeset-cover.sh divine-guidance`.
- `text/<chapter>.md`: each chapter's prose (for Lesser Faiths, its introduction).
- `text/lesser_faiths/<faith>.md`: one lesser faith per file, in the order `chapters/lesser_faiths.typ` lists them; the Guild Directory includes some, as it does the churches.
- `text/churches/<church>.md`: one church per file, in the order `chapters/churches.typ` lists them. Divine Guidance owns a faith's text: the Guild Directory's churches include their essentials from these files (`faith`), and a `<!-- power: … -->` line includes the church's denominational miracle from Words From Above.
- `data/faiths/`: the Local Faiths chapter, one faith from the Almanacs per file (`feature-entry`, #182), in file-name order.
