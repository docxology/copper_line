# Reading Declared Resource Use and Commitments with Copper Line

**Source version 2026.12.29 (2026-12-29)**

Project maintainers and reviewers can use Copper to see which finite resources a snapshot records as used or committed, which limits the supplied bounds support, and what the entries say about bearers.

Copper reads one explicitly dated allocation snapshot. It adds nonnegative integer intervals for recorded use and **remaining** commitments within each exact resource pool. It preserves proposals, unknown quantities, entry-level attribution, protected attribution, and contestation. It never sums incomparable resources or turns a budget into a fairness, authority, consent, or permission verdict.

The December 10, 2026 working paper is version 0.3.0. Its version DOI identifies the manuscript edition. The [v0.3.0 GitHub release](https://github.com/docxology/copper_line/releases/tag/v0.3.0) identifies the tagged prior software and its qualification evidence. This 2026.12.29 source tree carries post-release consistency and figure-display fixes and asserts no new DOI.
[Working paper 0.3.0](https://doi.org/10.5281/zenodo.25069691) · [Software v0.3.0](https://github.com/docxology/copper_line/releases/tag/v0.3.0)

The [release history](CHANGELOG.md#github-release-history) records the public 0.3.0 release with its uploaded assets and the earlier private 0.2.0 and 0.1.0 GitHub source releases.

## Install and read independently

Use Python 3.10 or later, Git, and a shell. Installation builds the package with setuptools. The installed reader uses only the Python standard library and works offline. With repository access, run:

```sh
git clone https://github.com/docxology/copper_line.git
cd copper_line
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/copper-line report examples/finite-time.json --as-of 2026-11-08
```

The synthetic example declares capacity 8 person-hours, use 2, and remaining commitment 5. Hand-derived expectation: exposure [7,7], headroom [1,1], `COPPER_WITHIN_DECLARED_LIMIT`. This is calculation from declarations, not an observed real allocation. `--as-of` dates the reading; it does not filter the inclusive accounting period.

```sh
.venv/bin/copper-line archive examples/finite-time.json --as-of 2026-11-08 --output allocation-archive.json
.venv/bin/copper-line replay allocation-archive.json
.venv/bin/copper-line envelope examples/finite-time.json --as-of 2026-11-08 --output allocation-envelope.json
```

Envelope source references may be empty for disclosure-reviewed synthetic export. Neither empty nor supplied references authenticate content or approve disclosure. A private report/archive can contain protected bearer references; do not publish it merely because an envelope can be computed.

## Native semantics

For one pool, sum valid recorded-use and outstanding-commitment lower/upper bounds as L/U. Complete exposure is exceeded if L > capacity, uncertain if L ≤ capacity < U, and within if U ≤ capacity. Unknown included quantities block within, while a known lower bound already above capacity still proves exceedance. Signed complete headroom is [capacity−U, capacity−L]. Partial known subtotals are never finite bounds on total unknown exposure.

Malformed schema or quantities are rejected without a numeric report. Duplicate identities, unknown pools, or mismatched units/periods are retained as blocking intake in a native `COPPER_INPUT_REJECTED` report. Such structural ambiguity blocks completeness globally; unambiguous valid quantities remain explicitly partial. Every original entry remains in the declaration and burden vector. Proposal uncertainty is independent of exposure uncertainty; proposal-only pools have `COPPER_NO_ENTRIES`, not success. Empty declarations have `COPPER_NO_ALLOCATION`.

Contestation or a missing authorization never subtracts recorded use. A cancellation-looking reference is just text. Copper cannot detect omitted use across independently authored snapshots. Callers must supply remaining commitments without counting already recorded use again.

## Documentation and reproducibility

The [documentation index](docs/README.md) links the authoritative topic guides.

- [Standalone operation and commands](docs/standalone.md)
- [Public API](docs/api.md)
- [Strict schemas, archives, and envelope](docs/schema.md)
- [Scope and nonclaims](docs/nonclaims.md)
- [Native manuscript and publication sources](docs/manuscript/README.md)
- [Changelog](CHANGELOG.md)

The source workflow defines native jobs for Python 3.10–3.15, separate installed wheel and source distribution checks, and a real-librsvg figure job. See [development and CI](docs/standalone.md#development-and-ci) for the lock, commands, and coverage floor. Run the authored gates at the locked qualification runtime:

```sh
uv sync --locked --extra dev --python 3.15.2
uv run --no-sync ruff check src tests scripts
uv run --no-sync ruff format --check src tests scripts
uv run --no-sync mypy src/copper_line
uv run --no-sync pytest
uv run --no-sync python -m build --no-isolation
```

The build backend is pinned to the reviewed setuptools version recorded in `pyproject.toml` and `uv.lock`. Build from the synced development environment with `--no-isolation`; update the pin in both files together and rerun the qualification gates before release.

Build native figures using real librsvg (macOS: `brew install librsvg`; Debian/Ubuntu: `apt-get install librsvg2-bin`):

```sh
uv run --no-sync copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

The cover follows the worked snapshot from pool declaration through included rows to reported bounds. The exposure plate labels known subtotals, completeness, and signed headroom. The figures use the same native report as the CLI and emit deterministic SVG, real PNG, renderer provenance and figure registry 2.0. `--svg-only` emits SVG and its registry. The [manuscript guide](docs/manuscript/README.md#render-and-validate-locally) gives the separate PDF, HTML and EPUB workflow.

## Relationship to the family

Copper owns dimensioned allocation arithmetic, not Black method coverage, Golden aspiration, White absence, Silver custody, Blue care, Green practice, or Iron recovery comparisons. No favorable quantity finding clears a Red refusal or supplies Violet consent. Witness may retain a Copper envelope without interpreting or compensating its native vector. Main reads the explicit binding descriptor and native vocabulary, not the evaluator. These boundaries do not establish empirical demand for a separate instrument.

## Authorship and licenses

Daniel Ari Friedman · [ORCID 0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) · Active Inference Institute · daniel@activeinference.institute.

Code uses [Apache-2.0](LICENSE). Authored prose and original figure designs use [CC-BY-4.0](LICENSE-PROSE). Citation and release metadata are in [CITATION.cff](CITATION.cff), [codemeta.json](codemeta.json), and [.zenodo.json](.zenodo.json).
