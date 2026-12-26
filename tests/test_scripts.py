"""Repository-standard scripts and generated API documentation checks."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "build_api_docs.py"


def _load_generator():
    spec = importlib.util.spec_from_file_location("copper_build_api_docs", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_checked_in_api_docs_index_is_current_and_covers_public_api():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr
    index = (ROOT / "docs" / "api" / "index.md").read_text(encoding="utf-8")
    for expected in (
        "# API Reference — Copper Line",
        "copper_line.archive",
        "copper_line.model",
        "load_archive",
        "read_allocation",
        "report_envelope",
        "COPPER_RULES",
        "CopperReport",
        "COPPER_RECORDED_USE",
        "LINE_SET_BINDING",
    ):
        assert expected in index, expected


def test_api_docs_generator_write_check_round_trip(tmp_path):
    module = _load_generator()
    target = tmp_path / "index.md"
    module.INDEX = target
    assert module.main(["--check"]) == 1
    assert module.main(["--write"]) == 0
    assert target.is_file()
    assert module.main(["--check"]) == 0
