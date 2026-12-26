# copper_line — canonical backlog

Open, owner-local work only. Completed work belongs in `CHANGELOG.md` and Git history.

## Maintenance and release alignment — 2026-12-24

- Run the full native, installed wheel/source distribution, typing, reproducibility, link, real-librsvg figure, and pinned Template manuscript qualification gates at the locked runtime.
- Prepare any 0.3.1 tag or GitHub Release only through the owner's governed workflow; preserve the v0.3.0 tag, release assets, and working-paper DOI 10.5281/zenodo.25069691 without inventing a new DOI.

## Dated maintenance evidence

### 2026-12-25

- `uv lock --check` against the 0.3.1 `pyproject.toml` resolved the locked environment (24 packages) with exit code 0; the prior open lock-confirmation item is closed.
- Tracked manuscript SVG plates `docs/manuscript/figures/copper-line-cover.svg` and `docs/manuscript/figures/copper-exposure.svg` are byte-identical to `copper_line.figures.build_all` output for `examples/finite-time.json` at review date `2026-11-08` with `rasterize=False`; `tests/test_figures.py` verifies equality, so no regeneration was required and the prior open item is closed.

## Dated review history

### Workflowz review — 2026-11-10

No concrete improvement survived this bounded review. Coverage included the maintenance contract, README, Python/build/test configuration, declaration and report models, evaluator, CLI, registry, report/envelope projections, and the supplied archive, figure, and CLI-test excerpts. The visible arithmetic preserves unknown exposure and blocking intake; no production mock, fallback, stub, or silent substitute was established. Python is declared as `>=3.10` with classifiers through 3.15 and Ruff target `py310`; the packet supplies no dependency, deployment, fixture, or reproducibility constraint that justifies changing those pins or selecting 3.15.2 as a minimum. Re-review on a concrete correctness failure or a source change to declaration validation, exposure/capacity accounting, archive replay, envelope projection, or figure generation.
