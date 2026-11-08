# Standalone operation

Copper 0.1.0 requires Python ≥3.10, with native CI covering 3.10–3.15. Runtime uses only Python's standard library. An authorized source copy or wheel is sufficient; neither Main nor another instrument is needed. Installation performs no evaluation or reference fetching. Build isolation requires setuptools ≥77; distribution building uses the separate `build` frontend. Those are build dependencies, not allocation-evaluator dependencies.

## Commands

Run from the repository root after `python -m pip install .`:

```sh
copper-line report examples/finite-time.json --as-of 2026-11-08 --output report.json
copper-line archive examples/finite-time.json --as-of 2026-11-08 --output archive.json
copper-line replay archive.json --output replayed-report.json
copper-line envelope examples/finite-time.json --as-of 2026-11-08 --source-ref synthetic:reviewed-example --output envelope.json
```

Every command also works through `python -m copper_line`. Output is canonical UTF-8 JSON followed by one newline. Omit `--output` to write to stdout. No directories are implicitly created for report output. Source-reference values are stored, never fetched. An omitted source reference is permitted for disclosure-reviewed synthetic export, not approval to publish a real private reading.

Exit 0: representable native reading, including exceeded, uncertain, no-entries, and no-allocation findings. It is **not** a favorable allocation verdict. Exit 1: emitted native report/archive/envelope has blocking semantic intake (`COPPER_INPUT_REJECTED`). Exit 2: malformed schema/JSON, invalid caller configuration/date, incompatible/tampered archive, file/encoding error, or argparse usage error; no numeric success report. Native diagnostics use JSON on stderr; argparse retains its ordinary usage diagnostics. Replay retains the original explicit review date.

## Figures and manuscript

```sh
copper-line-figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

Install real librsvg first. `COPPER_LINE_RSVG_CONVERT` may name the executable. The builder records its actual version, executable hash, platform, locale/fontconfig environment, native report digest, registry digest, SVG hash, and PNG hash. External library/font inventories are not fully captured; portable PNG byte identity is not claimed. `--svg-only` deliberately does not invent PNGs or provenance. All figure basenames begin `copper-`.

`docs/manuscript/config.yaml` enables PDF, HTML, and EPUB with en-US metadata. Render it using the authorized existing manuscript pipeline only after native figures are built; the native package does not install or imitate that pipeline. The cover configuration points to the actual generated PNG. Source ownership does not imply a rendered publication exists.

## Development and CI

Tests use `unittest`, requiring no third-party runner. After installation, run `python -m unittest discover -s tests -v`. Build with `python -m build`; install wheel, exercise tests/CLI, then independently install the source distribution and exercise consumer behavior. CI does this for each declared interpreter. A separate renderer job actually rasterizes both plates. There is no automatic release, upload, DOI reservation, or deposit workflow.

The native registry is descriptive and versioned, not a policy extension mechanism. Changing evaluator semantics requires a coherent new native/evaluator/schema contract and new archives, not passing arbitrary rules to the reader. Archives from incompatible producing contracts are rejected rather than migrated silently.
