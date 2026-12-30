import json
from pathlib import Path
import re
import subprocess
import sys

import copper_line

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


def test_sdist_manifest_includes_root_compliance_files():
    manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
    included = set()
    for line in manifest.splitlines():
        if line.startswith("include "):
            included.update(line.split()[1:])
    required = {
        "README.md",
        "LICENSE",
        "LICENSE-PROSE",
        "CITATION.cff",
        "CHANGELOG.md",
        "AGENTS.md",
        "CONTRIBUTING.md",
        "pyproject.toml",
        "codemeta.json",
        "compliance_profile.yaml",
        "run.sh",
        ".zenodo.json",
    }
    assert required <= included
    for name in required:
        assert (ROOT / name).is_file(), name


def test_version_literal_is_defined_in_package_init_and_registry_reexports_it():
    from copper_line import registry

    init = (ROOT / "src" / "copper_line" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'^__version__ = "([^"]+)"$', init, re.MULTILINE)
    assert match, "package __init__.py must define a literal __version__"
    assert match.group(1) == copper_line.__version__
    assert registry.__version__ == copper_line.__version__


def test_manuscript_config_lists_only_maintained_sections():
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    match = re.search(r"^files:\n((?:  - .*\n)+)", config, re.MULTILINE)
    assert match
    names = [line.strip()[2:] for line in match.group(1).splitlines()]
    expected = [
        "00_abstract.md",
        "01_introduction.md",
        "02_method.md",
        "03_arithmetic.md",
        "04_examples.md",
        "05_limits.md",
        "06_conclusion.md",
        "99_references.md",
    ]
    assert names == expected
    for name in expected:
        assert (ROOT / "docs" / "manuscript" / name).is_file(), name
    for stub in ("02_methods.md", "03_results.md", "04_discussion.md"):
        assert not (ROOT / "docs" / "manuscript" / stub).exists(), stub
    assert ("standard" + "-compliance") not in "".join(
        (ROOT / "docs" / "manuscript" / name).read_text(encoding="utf-8") for name in expected
    )


def test_manuscript_cover_path_resolves():
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    match = re.search(r'^\s+image:\s+"([^"]+)"$', config, re.MULTILINE)
    assert match
    manuscript = ROOT / "docs" / "manuscript"
    cover = (manuscript / match.group(1)).resolve()
    assert cover.is_relative_to((manuscript / "figures").resolve())
    assert cover.is_file()


def test_checked_in_markdown_links_resolve():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_markdown_links.py")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
