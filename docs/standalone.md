# Standalone operation

Copper requires Python ≥3.10, with native CI covering 3.10–3.15. Runtime uses only Python's standard library. An authorized source copy or wheel is sufficient; neither Main nor another instrument is needed. Installation performs no evaluation or reference fetching. Build isolation requires setuptools ≥77; distribution building uses the separate `build` frontend. Those are build dependencies, not allocation-evaluator dependencies.

## Commands

Run from the repository root after `python -m pip install .`:

```sh
copper-line report examples/finite-time.json --as-of 2026-11-08 --output report.json
copper-line archive examples/finite-time.json --as-of 2026-11-08 --output archive.json
copper-line replay archive.json --output replayed-report.json
copper-line envelope examples/finite-time.json --as-of 2026-11-08 --source-ref synthetic:reviewed-example --output envelope.json
```

Every command also works through `python -m copper_line`. Output is canonical UTF-8 JSON followed by one newline. Omit `--output` to write to stdout. No directories are implicitly created for report output. Source-reference values are stored, never fetched. An omitted source reference is permitted for disclosure-reviewed synthetic export, not approval to publish a real private reading.

Integer quantities and signed report headroom are lossless decimal JSON numbers without a native digit-count bound. Native parsing, output, hashing, and figure display do not depend on or change Python's process-wide integer-string conversion limit. Downstream consumers must retain exact integers and admit their decimal length; converting through floats, strings, or a decoder's smaller integer domain does not preserve the native contract.

Exit 0: representable native reading, including exceeded, uncertain, no-entries, and no-allocation findings. It is **not** a favorable allocation verdict. Exit 1: emitted native report/archive/envelope has blocking semantic intake (`COPPER_INPUT_REJECTED`). Exit 2: malformed schema/JSON, invalid caller configuration/date, incompatible/tampered archive, file/encoding error, or argparse usage error; no numeric success report. Native diagnostics use JSON on stderr; argparse retains its ordinary usage diagnostics. Replay retains the original explicit review date.

## Figures and manuscript

```sh
copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

Install real librsvg first. `COPPER_LINE_RSVG_CONVERT` may name the executable. The builder records its actual version, executable hash, platform, locale/fontconfig environment, native report digest, registry digest, SVG hash, and PNG hash. External library/font inventories are not fully captured; portable PNG byte identity is not claimed. `--svg-only` deliberately does not invent PNGs or provenance. Rebuilding removes only the builder's previous fixed-name PNGs, raster sidecars, and registry before replacement; a failed raster rebuild leaves no old raster publication claim. Unrelated files survive, and the registry is written last. All figure basenames begin `copper-`.

The exposure plate wraps complete identities, units, and decimal quantities at a fixed readable font size, growing vertically instead of truncating text or shrinking fonts. Pool state, exposure completeness, and proposal completeness occupy separate labeled lines, with each pool's inclusive accounting period shown explicitly. Accessible descriptions retain the full unwrapped values. SVG-only generation is not sufficient for the maintained manuscript's fixed PNG paths: run a successful real raster build before rendering.

`docs/manuscript/config.yaml` enables PDF, HTML, and EPUB with en-US metadata. Render it using the authorized existing manuscript pipeline only after native figures are built; the native package does not install or imitate that pipeline. The cover configuration points to the actual generated PNG. Source ownership does not imply a rendered publication exists.

## Development and CI

The genuine `uv.lock` records the development dependency resolution; runtime dependencies remain empty. For a new development environment, use `uv sync --locked --extra dev --python 3.14`, then run the gates through `.venv/bin/python`. The Python requirement remains ≥3.10; selecting 3.14 for local qualification does not raise the consumer floor.

The full native suite uses pytest, including standard-library `unittest` cases and CLI capture tests. Run `python -m pytest` for branch-inclusive coverage enforcement. Build with `python -m build`; install the wheel and source distribution into separate environments and exercise consumer behavior. CI declares each supported interpreter. Real librsvg tests run when the renderer is installed; the separate renderer job always rasterizes both plates. There is no automatic release, upload, DOI reservation, or deposit workflow.

CI also installs the wheel and source distribution without dependencies into separate clean environments. Run each environment's Python with `-I scripts/check_distribution.py examples/finite-time.json` to verify installed-package custody, version agreement, the native API and both CLI entry paths, exact archive replay, and complete-report envelope binding from a temporary working directory. The probe uses only the standard library and the installed package; development extras and the checkout cannot satisfy imports.

The native registry is descriptive and versioned, not a policy extension mechanism. Changing evaluator semantics requires a coherent new native/evaluator/schema contract and new archives, not passing arbitrary rules to the reader. Archives from incompatible producing contracts are rejected rather than migrated silently.
