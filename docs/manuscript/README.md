# Native manuscript sources

The Copper Line: Finite Resources, Explicit Bounds, and Visible Burdens. Daniel Ari Friedman, Active Inference Institute, ORCID 0000-0001-6232-9096. Source version 0.2.0, November 9, 2026. Authored prose CC-BY-4.0; code Apache-2.0.

The manuscript consists of `preamble.md` and numbered sections `00_abstract.md` through `06_conclusion.md`, then `99_references.md`, with `references.bib`. `config.yaml` follows the existing native manuscript configuration pattern and enables PDF/HTML/EPUB in en-US. The earlier 0.1.0 private GitHub Release is not a DOI deposit or evidence for this edition. The manuscript presents specification and synthetic examples, not an empirical validation study; native tool qualification has separate source-bound receipts.

Before rendering, install the native package and real librsvg and run from the repository root:

```sh
copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

The builder writes `copper-line-cover.svg/.png`, `copper-exposure.svg/.png`, real PNG provenance sidecars, and `figure_registry.json` schema 2.0. The report-value plate consumes the sole native evaluator. The cover is explicitly symbolic. Generated outputs are not checked in as fabricated source artifacts. Use the authorized existing publication pipeline to render this manuscript configuration; it is separate from the standard-library native package. Native package CI checks the source/runtime distributions and real figures, not the external manuscript pipeline.

Figure labels are `fig:copper-cover` and `fig:copper-exposure`; accessible descriptions travel in the figure registry. The configured cover image is `../../output/figures/copper-line-cover.png` relative to this directory. The native figures have copper-prefixed basenames to avoid omnibus collisions. PDF/HTML/EPUB evidence, decoded-output privacy checks, dependency locking, and actual release receipts belong to final parent-owned publication custody. Do not equate authored configuration with a completed render.
