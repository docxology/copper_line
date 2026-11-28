# The Copper Line

**Version 0.2.0 · November 9, 2026 · private native source edition**

What finite resources are used or committed, who bears those quantities, and where do declared limits or attribution remain open?

Copper reads one explicitly dated allocation snapshot. It adds nonnegative integer intervals for recorded use and **remaining** commitments within each exact resource pool. It preserves proposals, unknown quantities, entry-level attribution, protected attribution, and contestation. It never sums incomparable resources or turns a budget into a fairness, authority, consent, or permission verdict.

Version 0.1.0 has a completed private [GitHub source release](https://github.com/docxology/copper_line/releases/tag/v0.1.0). That is not a DOI deposit or empirical evaluation. Current source, generated evidence, and release custody remain distinct; no PyPI or private deposit automation is configured.

## Install and read independently

Declared Python floor: 3.10; the CI matrix targets 3.10–3.15. Standard-library-only runtime, no sibling imports or network access. From an authorized local source copy:

```sh
python -m pip install .
copper-line report examples/finite-time.json --as-of 2026-11-08
python -m copper_line report examples/finite-time.json --as-of 2026-11-08
```

The synthetic example declares capacity 8 person-hours, use 2, and remaining commitment 5. Hand-derived expectation: exposure [7,7], headroom [1,1], `COPPER_WITHIN_DECLARED_LIMIT`. This is calculation from declarations, not an observed real allocation. `--as-of` dates the reading; it does not filter the inclusive accounting period.

```sh
copper-line archive examples/finite-time.json --as-of 2026-11-08 --output allocation-archive.json
copper-line replay allocation-archive.json
copper-line envelope examples/finite-time.json --as-of 2026-11-08 --output allocation-envelope.json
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

The declared native CI matrix builds distributions, exercises installed wheels and source distributions, and requires lint, formatting, typing, and at least 90% branch-inclusive coverage. Version 0.1.0 passed local qualification, but its hosted native/figure jobs did not start because of the Actions budget; a configured matrix is not evidence that every hosted target ran. Current-version qualification is separate. Run the gates locally:

```sh
python -m pip install '.[dev]'
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src/copper_line
python -m pytest
python -m build
python -m pip install --force-reinstall --no-deps dist/*.whl
copper-line report examples/finite-time.json --as-of 2026-11-08
```

Build native figures using real librsvg (macOS: `brew install librsvg`; Debian/Ubuntu: `apt-get install librsvg2-bin`):

```sh
copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

This emits deterministic SVG, real PNG, renderer/environment/source/output sidecars, and figure registry 2.0. `--svg-only` emits only honest SVG evidence. The cover is symbolic, not measured. Manuscript PDF/HTML/EPUB rendering belongs to the external publication toolchain, not runtime dependencies.

## Relationship to the family

Copper owns dimensioned allocation arithmetic, not Black method coverage, Golden aspiration, White absence, Silver custody, Blue care, Green practice, or Iron recovery comparisons. No favorable quantity finding clears a Red refusal or supplies Violet consent. Witness may retain a Copper envelope without interpreting or compensating its native vector. Main reads the explicit binding descriptor and native vocabulary, not the evaluator. These boundaries do not establish empirical demand for a separate instrument.

## Authorship and licenses

Daniel Ari Friedman · [ORCID 0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) · Active Inference Institute · daniel@activeinference.institute.

Code: [Apache-2.0](LICENSE). Authored prose and original figure designs: [CC-BY-4.0](LICENSE-PROSE). See `CITATION.cff`; no DOI is asserted.
