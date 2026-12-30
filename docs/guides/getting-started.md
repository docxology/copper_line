# Getting started

Source version 2026.12.29 (2026-12-29)

## Install and run

Copper needs Python 3.10 or later and no runtime dependencies. From a
checkout, create the locked development environment and install the package:

```bash
uv sync --locked --extra dev --python 3.15.2
uv run --no-sync copper-line report examples/finite-time.json --as-of 2026-11-08
```

## Run the local checks

```bash
uv run --no-sync pytest
```

The full gate list — lint, format, typing, API-doc freshness, Markdown links,
build reproducibility, distribution consumers, and figure rendering — is in
[../verification.md](../verification.md). `./run.sh help` lists convenience
targets. The repository contract is [../repository-standard.md](../repository-standard.md).
