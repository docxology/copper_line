# Verification — copper_line

Run these checks from a clean checkout with the locked development environment:

```bash
uv sync --locked --extra dev --python 3.15.2
```

The package supports Python 3.10–3.15 and uses only the standard library at
runtime. Development and verification tools come from the `dev` extra and
`uv.lock`.

## Native source gates

| Command | Proves |
| --- | --- |
| `uv lock --check` | `uv.lock` agrees with `pyproject.toml` |
| `uv run --no-sync ruff check src tests scripts` | Static lint rules pass across source, tests, and scripts |
| `uv run --no-sync ruff format --check src tests scripts` | Source, tests, and scripts match configured formatting |
| `uv run --no-sync mypy src/copper_line` | Public type annotations and package type consistency check |
| `uv run --no-sync pytest` | Full native test suite passes with branch-inclusive coverage >=90% (`--cov=copper_line --cov-branch --cov-report=term-missing`) |
| `uv run --no-sync python -m build --no-isolation` | Wheel and sdist build with the pinned setuptools backend |
| `uv run --no-sync python scripts/check_build_reproducibility.py` | Two clean builds produce identical wheel bytes and identical sdist member contents |
| `uv run --no-sync python scripts/check_markdown_links.py` | Every checked-in Markdown relative link and image resolves |
| `uv run --no-sync python scripts/build_api_docs.py --check` | `docs/api/index.md` matches the AST-generated public API index for `src/copper_line/` |
| `uv run --no-sync python scripts/check_distribution.py examples/finite-time.json` | An independently installed wheel or sdist exposes the `copper-line` entry point, PEP 561 `py.typed`, worked exposure and headroom, CLI/module parity, archive replay, and envelope binding |
| `uv run --no-sync mypy --python-executable <installed-python>/bin/python scripts/check_typing.py` | Installed wheel distribution ships working public type information |

Install each built distribution into a separate dependency-free environment
before running `check_distribution.py` and `check_typing.py`:

```bash
install_root="$(mktemp -d)"
uv venv --python 3.15.2 "$install_root/wheel"
uv pip install --python "$install_root/wheel/bin/python" --no-deps dist/*.whl
"$install_root/wheel/bin/python" -I scripts/check_distribution.py examples/finite-time.json
uv run --no-sync mypy --python-executable "$install_root/wheel/bin/python" scripts/check_typing.py
uv venv --python 3.15.2 "$install_root/sdist"
uv pip install --python "$install_root/sdist/bin/python" --no-deps dist/*.tar.gz
"$install_root/sdist/bin/python" -I scripts/check_distribution.py examples/finite-time.json
```

## Manuscript and figures

The source manuscript is `docs/manuscript/` with `config.yaml` listing the
eight ordered sections `00_abstract.md` through `99_references.md`. Every
listed section exists, is non-empty, and contains no unresolved placeholders.
Native figure generation uses real `rsvg-convert` from librsvg
(`brew install librsvg` or `apt-get install librsvg2-bin`) and is verified by
`uv run --no-sync pytest tests/test_figures.py`; the tracked SVG plates under
`docs/manuscript/figures/` are exact builder output for
`examples/finite-time.json` at `2026-11-08`.

PDF, HTML, and EPUB rendering uses the pinned `docxology/template` pipeline
documented in [`manuscript/README.md`](manuscript/README.md#render-and-validate-locally).
This repository does not ship a local `scripts/render_manuscript.py` or
`scripts/check_compliance.py`.

## Repository-standard checks

The canonical checker lives in `docxology/template_docxology_public` and is not
vendored here. Run it from a checkout of that repository against this
repository root:

```bash
python scripts/check_compliance.py --root /path/to/copper_line
```

Locally, version and citation agreement across `pyproject.toml`,
`src/copper_line/__init__.py`, `CITATION.cff`, `docs/manuscript/config.yaml`,
`codemeta.json`, `.zenodo.json`, and the newest released `CHANGELOG.md` heading
are enforced by `tests/test_publication_metadata.py`. The generated API index,
distribution manifest coverage, archive validation, and figure Unicode display
escaping are enforced by the native pytest suite, and the CI workflow runs the
same gates.

`./run.sh help` lists convenience targets (`lint`, `typecheck`, `test`,
`links`, `api`, `api-check`, `build`, `repro`, `dist`, `all`).

## Expected results

All checks exit 0. `check_build_reproducibility.py` reports identical wheel
bytes and identical sdist member contents. `build_api_docs.py --check` prints
`docs/api/index.md is current`. `check_distribution.py` prints a JSON summary
with exposure `[7, 7]`, headroom `[1, 1]`, exact archive replay, and the
complete-report envelope reference. `pytest` passes with branch-inclusive
coverage at or above the 90% gate.

## What is not claimed

- Passing these checks is repository hygiene and calculation correspondence,
  not empirical allocation evidence, source authenticity, or authority.
- The tracked manuscript SVGs are deterministic builder output for synthetic
  fixtures; real PNG rasterization records environment-dependent provenance and
  claims no portable PNG byte identity.
- The pinned `docxology/template` manuscript build is a separate publication
  preparation workflow described in [`manuscript/README.md`](manuscript/README.md).
