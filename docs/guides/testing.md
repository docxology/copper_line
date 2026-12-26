# Testing

Tests live under `tests/` and run with:

```bash
uv sync --locked --extra dev --python 3.15.2
uv run --no-sync pytest
```

The pytest configuration enables branch-inclusive coverage for `copper_line`
with a 90% `fail_under` gate. For a focused run without coverage collection use
`uv run --no-sync pytest --no-cov tests/test_figures.py` or another test module.
Real librsvg raster tests run when `rsvg-convert` is available and are skipped
locally otherwise; CI installs librsvg and fails if the real-renderer figure
test is skipped.

CI in `.github/workflows/` invokes lint, format, typing, the test suite,
Markdown-link checks, API-index freshness, distribution, and real-renderer
figure jobs. Keep tests deterministic, offline, and based on real files or
crafted temporary fixtures.
