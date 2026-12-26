# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`, `files`)
- `references.bib` — bibliography
- sections listed in `files`: `00_abstract.md`, `01_introduction.md`,
  `02_method.md`, `03_arithmetic.md`, `04_examples.md`, `05_limits.md`,
  `06_conclusion.md`, and `99_references.md`
- `figures/` — tracked builder-generated SVG plates and their provenance notes

Validate that every listed section exists, is non-empty, and has no unresolved
placeholders (`{{token}}` or `<<TOKEN>>`). The native figure builder writes
deterministic SVGs and a figure registry; real PNG rasterization needs
`rsvg-convert`. PDF, HTML, and EPUB rendering uses the pinned
`docxology/template` pipeline in a separate checkout. The exact commands and
local validation expectations are in
[`../manuscript/README.md`](../manuscript/README.md#render-and-validate-locally).

This repository does not ship a local `scripts/render_manuscript.py`; the
manuscript validation checks are enforced by the native tests and documented in
[`../verification.md`](../verification.md).
