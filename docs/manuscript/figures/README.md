# Copper Line manuscript figures

The tracked SVG plates in this directory are exact builder output for the
bundled synthetic declaration `examples/finite-time.json` at the review date
`2026-11-08`:

- `copper-line-cover.svg` — worked cover plate following the first pool from
  declaration through arithmetic to the reported bounds.
- `copper-exposure.svg` — native exposure vector with capacity state, exposure
  completeness, proposal completeness, signed headroom, and inclusive period.

They are disclosure-reviewed projections of the complete native report and must
not be hand-edited. Regenerate them with `copper_line.figures.build_all` or the
native figure command described in
[the standalone guide](../../standalone.md#figures-and-manuscript). Rendered
PNGs, renderer provenance sidecars, reports, and the figure registry are
regenerable artifacts under the ignored `output/figures/` directory rather than
tracked manuscript sources. `docs/manuscript/config.yaml` supplies the cover
image path and alternative text.
