# Docs

Design documents for the project, beside the code and content they describe.

- `product/`: the product architecture, in non-technical terms: every feature as a page in a hierarchy named by its FQN (`labyrinthe::books::content::references`), with its user stories, business rules and the features it uses and depends on. Start at `product/README.md`. Each page's front matter is checked, and its links generated, by `scripts/product.sh` (`devbox run product`).
