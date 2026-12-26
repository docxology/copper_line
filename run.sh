#!/usr/bin/env bash
# Convenience entry point for Copper Line native and repository-standard checks.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

usage() {
  cat <<'EOF'
Usage: ./run.sh <command>

Commands:
  lint        Run ruff check and format check
  typecheck   Run mypy over src/copper_line
  test        Run the test suite with branch-inclusive coverage
  links       Check checked-in Markdown links and images
  api         Regenerate docs/api/index.md
  api-check   Verify docs/api/index.md is current
  build       Build wheel and sdist with --no-isolation
  repro       Verify reproducible wheel/sdist build contents
  dist        Build and verify isolated wheel/sdist consumers and wheel typing
  all         Run lint, typecheck, api-check, links, test, build, and repro
EOF
}

case "${1:-all}" in
  lint)
    "$PY" -m ruff check src tests scripts
    "$PY" -m ruff format --check src tests scripts
    ;;
  typecheck)  "$PY" -m mypy src/copper_line ;;
  test)       "$PY" -m pytest ;;
  links)      "$PY" scripts/check_markdown_links.py ;;
  api)        "$PY" scripts/build_api_docs.py --write ;;
  api-check)  "$PY" scripts/build_api_docs.py --check ;;
  build)      "$PY" -m build --no-isolation ;;
  repro)      "$PY" scripts/check_build_reproducibility.py ;;
  dist)
    "$PY" -m build --no-isolation
    root="$(mktemp -d)"
    trap 'rm -rf "$root"' EXIT
    python3 -m venv "$root/wheel"
    "$root/wheel/bin/python" -m pip install --no-deps dist/*.whl
    "$root/wheel/bin/python" -I scripts/check_distribution.py examples/finite-time.json
    "$PY" -m mypy --python-executable "$root/wheel/bin/python" scripts/check_typing.py
    python3 -m venv "$root/sdist"
    "$root/sdist/bin/python" -m pip install --no-deps dist/*.tar.gz
    "$root/sdist/bin/python" -I scripts/check_distribution.py examples/finite-time.json
    ;;
  all)
    "$PY" -m ruff check src tests scripts
    "$PY" -m ruff format --check src tests scripts
    "$PY" -m mypy src/copper_line
    "$PY" scripts/build_api_docs.py --check
    "$PY" scripts/check_markdown_links.py
    "$PY" -m pytest
    "$PY" -m build --no-isolation
    "$PY" scripts/check_build_reproducibility.py
    ;;
  -h|--help|help) usage ;;
  *) echo "unknown command: $1" >&2; usage >&2; exit 2 ;;
esac
