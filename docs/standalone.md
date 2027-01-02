# Standalone operation

Copper requires Python ≥3.10, with native CI covering 3.10–3.15. Runtime uses only Python's standard library. An authorized source copy or wheel is sufficient; neither Main nor another instrument is needed. Installation performs no evaluation or reference fetching. The build backend is pinned to the reviewed setuptools release declared in `[build-system]` and in the locked development environment; distribution building uses the separate `build` frontend with `--no-isolation`. Those are build dependencies, not allocation-evaluator dependencies.

## Commands

Run from the repository root after `python -m pip install .`:

```sh
copper-line report examples/finite-time.json --as-of 2026-11-08 --output report.json
copper-line archive examples/finite-time.json --as-of 2026-11-08 --output archive.json
copper-line replay archive.json --output replayed-report.json
copper-line envelope examples/finite-time.json --as-of 2026-11-08 --output envelope.json
```

Every command also works through `python -m copper_line`. Output is canonical UTF-8 JSON followed by one newline. Choose a separate file for `--output`, or omit it to write to stdout. No directories are implicitly created for report output. Source-reference values are stored, never fetched. An omitted source reference is permitted for disclosure-reviewed synthetic export, not approval to publish a real private reading.

Integer quantities and signed report headroom are lossless decimal JSON numbers without a native digit-count bound. Native parsing, output, hashing, and figure display do not depend on or change Python's process-wide integer-string conversion limit. Downstream consumers must retain exact integers and admit their decimal length; converting through floats, strings, or a decoder's smaller integer domain does not preserve the native contract.

Exit 0: representable native reading, including exceeded, uncertain, no-entries, and no-allocation findings. It is **not** a favorable allocation verdict. Exit 1: emitted native report/archive/envelope has blocking semantic intake (`COPPER_INPUT_REJECTED`). Exit 2: malformed schema/JSON, invalid caller configuration/date, incompatible/tampered archive, file/encoding error, or argparse usage error; no numeric success report. Native diagnostics use JSON on stderr; argparse retains its ordinary usage diagnostics. Replay retains the original explicit review date.

## Figures and manuscript

```sh
copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

Install real librsvg first. `COPPER_LINE_RSVG_CONVERT` may name the executable. The builder records its actual version, executable hash, platform, locale/fontconfig environment, native report digest, registry digest, SVG hash, and PNG hash. External library/font inventories are not fully captured; portable PNG byte identity is not claimed. `--svg-only` deliberately does not invent PNGs or provenance. Rebuilding removes only the builder's previous fixed-name PNGs, raster sidecars, and registry before replacement; a failed raster rebuild leaves no old raster publication claim. Unrelated files survive, and the registry is written last. All figure basenames begin `copper-`.

The cover follows the first pool as a worked example of the declaration, arithmetic, and output. The exposure plate wraps full identities, units, and decimal quantities at a fixed font size and grows vertically. Pool identities and units use reversible display escapes for backslashes, line breaks, tabs, and every other Unicode whitespace scalar so distinct declarations cannot collide under SVG whitespace handling. XML 1.0-ineligible text is rejected before escaping. Pool state, exposure completeness, and proposal completeness occupy separate labeled lines, with each pool's inclusive accounting period shown explicitly. Accessible descriptions retain the full unwrapped display values. Run a successful real raster build to generate publication PNGs and their provenance in `output/figures`; the source manuscript links the disclosure-reviewed synthetic SVG plates in `docs/manuscript/figures/`.

The [manuscript runbook](manuscript/README.md#render-and-validate-locally) gives the pinned template commands for PDF, HTML, and EPUB after the native figures are built.

## Development and CI

`uv.lock` records the development dependency resolution. Run `uv sync --locked --extra dev --python 3.15.2` for the release qualification environment, then run the gates through `uv run --no-sync` or `.venv/bin/python`. The declared consumer floor is Python 3.10. For compatibility checks, use a separate environment per supported Python minor version. CI resolves the declared gates from `uv.lock`, fails when the lock and `pyproject.toml` disagree, and pins every GitHub Action to a reviewed commit SHA.

The full native suite uses pytest, including standard-library `unittest` cases and CLI capture tests. Run `python -m pytest` for branch-inclusive coverage enforcement. Build with `python -m build --no-isolation` so the reviewed setuptools version comes from `uv.lock`; install the wheel and source distribution into separate environments and exercise consumer behavior. With a fixed `SOURCE_DATE_EPOCH`, repeated clean builds produce identical wheel bytes and identical sdist member contents; remaining sdist tar-entry timestamps are the documented non-reproducible input. `scripts/check_markdown_links.py` fails on any unresolved relative link or image in checked-in Markdown. CI declares each supported interpreter. Real librsvg tests run when the renderer is installed; the separate renderer job installs librsvg, executes the real-renderer figure tests (failing if they skip), and always rasterizes both plates. There is no automatic release, upload, DOI reservation, or deposit workflow.

Run `uv run --no-sync pytest --no-cov tests/test_worked_cases.py` to execute the manuscript cases alone. The focused command disables the suite-wide coverage floor. Run the full suite for the coverage gate.

CI also installs the wheel and source distribution without dependencies into separate clean environments. Run each environment's Python with `-I scripts/check_distribution.py examples/finite-time.json` to verify installed-package custody, version agreement, the `py.typed` marker, the native API and both CLI entry paths, exact archive replay, and complete-report envelope binding from a temporary working directory. The probe uses only the standard library and the installed package; development extras and the checkout cannot satisfy imports. A separate mypy check reads the installed wheel to confirm that its public declarations are exposed to type checkers.

The native registry is descriptive and versioned, not a policy extension mechanism. Changing evaluator semantics requires a coherent new native/evaluator/schema contract and new archives, not passing arbitrary rules to the reader. Archives from incompatible producing contracts are rejected rather than migrated silently.
