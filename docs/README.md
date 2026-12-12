# Docs

Design documents for the project, beside the code and content they describe.

- `product/`: the product architecture, in non-technical terms: every Labyrinthe product (the rulebooks in `product/books/`, the architecture itself in `product/architecture/`) and its features, existing and planned (by milestone), as pages in a hierarchy named by FQN (`labyrinthe::books::content::cross_references`), with its user stories, business rules and the features it uses and depends on. Start at `product/README.md`. Each page's front matter is checked, and its links generated, by `scripts/product.sh` (`devbox run product`).
