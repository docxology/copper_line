import json
from pathlib import Path
import re
import subprocess
import sys

import copper_line
from copper_line.codec import exact_date, load_declaration
from copper_line.evaluator import read_allocation
from copper_line.figures import native_svgs

ROOT = Path(__file__).resolve().parents[1]


def test_installed_package_ships_py_typed_marker():
    assert (Path(copper_line.__file__).parent / "py.typed").is_file()


def test_build_backend_is_pinned_in_pyproject_and_lock():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^requires = \["setuptools==([0-9][^"]*)"\]$', pyproject, re.MULTILINE)
    assert match, "build-system requires must pin an exact setuptools release"
    version = match.group(1)
    assert f'"setuptools=={version}"' in pyproject.split("[project]", 1)[1]
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert re.search(
        rf'^name = "setuptools"\nversion = "{re.escape(version)}"$', lock, re.MULTILINE
    )


def test_tracked_manuscript_figures_match_native_builder():
    declaration = load_declaration((ROOT / "examples" / "finite-time.json").read_bytes())
    native = read_allocation(declaration, as_of=exact_date("2026-11-08", "as_of"))
    sources = native_svgs(native)
    expected = {f"{figure_id}.svg": svg for figure_id, (svg, *_rest) in sources.items()}
    tracked = {
        path.name: path.read_text(encoding="utf-8")
        for path in (ROOT / "docs" / "manuscript" / "figures").glob("*.svg")
    }
    assert tracked == expected


def test_binding_declaration_matches_canonical_content_fields():
    declaration = json.loads(
        (ROOT / "data" / "binding_declaration.json").read_text(encoding="utf-8")
    )
    assert declaration == {
        "id": "copper_line",
        "color": "copper",
        "package_name": "copper_line",
        "question": (
            "What finite resources are used or committed, who bears those quantities, "
            "and where do declared limits or attribution remain open?"
        ),
        "job": "Dimensioned finite-pool exposure arithmetic with separate burden attribution",
        "must_not_become": (
            "A fairness score, consent substitute, spending authority, or permission "
            "to cross a refusal"
        ),
        "registry_noun": "allocation requirements",
        "verdict_noun": "pool exposure status",
        "working_position": None,
        "opus_stage": None,
    }


def test_manuscript_cover_path_resolves():
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    match = re.search(r'^\s+image:\s+"([^"]+)"$', config, re.MULTILINE)
    assert match
    assert (ROOT / "docs" / "manuscript" / match.group(1)).is_file()


def test_checked_in_markdown_links_resolve():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_markdown_links.py")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
