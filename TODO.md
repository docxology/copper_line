# copper_line — canonical backlog

Open, owner-local work only. Completed work belongs in `CHANGELOG.md` and Git history.

## Maintenance and release alignment — 2026-12-24

- [x] Confirm `uv lock` against the 0.3.1 `pyproject.toml` and keep `uv lock --check` green in the locked development environment. (Verified 2026-12-25: `uv lock --check` resolves 24 packages.)
- [x] Regenerate the tracked manuscript SVG plates from the 0.3.1 figure source and confirm deterministic equality with `copper_line.figures.native_svgs`. (Bound by `tests/test_manuscript_figures.py`.)
- Run the full native, installed wheel/source distribution, typing, reproducibility, link, real-librsvg figure, and pinned Template manuscript qualification gates at the locked runtime.
- Prepare any 0.3.1 tag or GitHub Release only through the owner's governed workflow; preserve the v0.3.0 tag, release assets, and working-paper DOI 10.5281/zenodo.25069691 without inventing a new DOI.

## Dated review history

### Workflowz review — 2026-11-10

No concrete improvement survived this bounded review. Coverage included the maintenance contract, README, Python/build/test configuration, declaration and report models, evaluator, CLI, registry, report/envelope projections, and the supplied archive, figure, and CLI-test excerpts. The visible arithmetic preserves unknown exposure and blocking intake; no production mock, fallback, stub, or silent substitute was established. Python is declared as `>=3.10` with classifiers through 3.15 and Ruff target `py310`; the packet supplies no dependency, deployment, fixture, or reproducibility constraint that justifies changing those pins or selecting 3.15.2 as a minimum. Re-review on a concrete correctness failure or a source change to declaration validation, exposure/capacity accounting, archive replay, envelope projection, or figure generation.
