"""Release metadata agreement across citation, package, and sidecars."""

from __future__ import annotations

import json
import re
from pathlib import Path

from copper_line import __version__

ROOT = Path(__file__).resolve().parents[1]
CITATION = ROOT / "CITATION.cff"
CODEMETA = ROOT / "codemeta.json"
ZENODO = ROOT / ".zenodo.json"
CONFIG = ROOT / "docs" / "manuscript" / "config.yaml"
CHANGELOG = ROOT / "CHANGELOG.md"
PYPROJECT = ROOT / "pyproject.toml"
REPOSITORY = "https://github.com/docxology/copper_line"
APACHE = "Apache-2.0"
APACHE_URL = "https://spdx.org/licenses/Apache-2.0"
WORKING_PAPER_DOI = "10.5281/zenodo.25069691"
FAMILY_DOI = "10.5281/zenodo.25069690"


def _citation() -> str:
    return CITATION.read_text(encoding="utf-8")


def _codemeta() -> dict:
    return json.loads(CODEMETA.read_text(encoding="utf-8"))


def _zenodo() -> dict:
    return json.loads(ZENODO.read_text(encoding="utf-8"))


def _cff_value(name: str) -> str:
    match = re.search(
        rf'^{re.escape(name)}:\s*(?:"([^"]+)"|([^\s#]+))\s*$',
        _citation(),
        re.MULTILINE,
    )
    assert match, f"top-level {name} missing from CITATION.cff"
    return match.group(1) or match.group(2)


def _preferred_citation_block() -> str:
    return _citation().split("preferred-citation:", 1)[1].split("\nkeywords:", 1)[0]


def _cff_keywords() -> list[str]:
    block = _citation().split("\nkeywords:\n", 1)[1]
    values = []
    for line in block.splitlines():
        if not line.startswith("  - "):
            break
        values.append(line[4:].strip().strip('"'))
    return values


def _project_value(key: str) -> str:
    in_project = False
    for line in PYPROJECT.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if line.startswith("["):
            in_project = stripped == "[project]"
            continue
        if not in_project:
            continue
        match = re.match(rf"{re.escape(key)}\s*=\s*\"([^\"]+)\"\s*$", stripped)
        if match:
            return match.group(1)
    raise AssertionError(f"{key} not found in [project] in pyproject.toml")


def _config_value(section: str, key: str) -> str:
    in_section = False
    for line in CONFIG.read_text(encoding="utf-8").splitlines():
        if line and not line[0].isspace() and not line.startswith("#"):
            in_section = line.strip() == f"{section}:"
            continue
        if not in_section:
            continue
        match = re.match(rf'\s+{re.escape(key)}:\s*"(.*)"\s*$', line)
        if match:
            return match.group(1)
    raise AssertionError(f"{section}.{key} not found in {CONFIG.name}")


def test_current_version_and_date_agree_across_metadata():
    version = __version__
    date = version[:10].replace(".", "-")
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)
    assert not re.search(r"^date-released:", _citation(), re.M)
    assert _config_value("publication", "release_status") == "unreleased"
    zenodo = _zenodo()
    codemeta = _codemeta()
    assert _project_value("version") == version
    assert _cff_value("version") == version
    assert _config_value("paper", "version") == version
    assert zenodo["version"] == version
    assert codemeta["version"] == version
    assert _config_value("paper", "date") == date
    assert "publication_date" not in zenodo
    assert "datePublished" not in codemeta
    assert codemeta["dateModified"] == date
    assert f"## [{version}] (planned)" in CHANGELOG.read_text(encoding="utf-8")


def test_license_and_repository_agree_across_metadata():
    zenodo = _zenodo()
    codemeta = _codemeta()
    assert _project_value("license") == APACHE
    assert _cff_value("license") == APACHE
    assert zenodo["license"] == APACHE
    assert codemeta["license"] == [APACHE_URL]
    assert _cff_value("repository-code") == REPOSITORY
    assert codemeta["codeRepository"] == REPOSITORY
    assert codemeta["repository"] == REPOSITORY
    assert codemeta["url"] == REPOSITORY
    assert codemeta["identifier"] == REPOSITORY
    supplements = [
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["relation"] == "isSupplementTo"
    ]
    assert supplements == [REPOSITORY]


def test_codemeta_and_zenodo_mirror_citation_identity():
    codemeta = _codemeta()
    zenodo = _zenodo()
    assert codemeta["name"] == zenodo["title"] == _cff_value("title")
    assert codemeta["description"] == _cff_value("abstract")
    author = codemeta["author"][0]
    assert author["givenName"] == "Daniel Ari"
    assert author["familyName"] == "Friedman"
    assert author["@id"] == "https://orcid.org/0000-0001-6232-9096"
    assert author["affiliation"]["name"] == "Active Inference Institute"
    assert author["email"] == "daniel@activeinference.institute"
    creator = zenodo["creators"][0]
    assert creator["name"] == "Friedman, Daniel Ari"
    assert creator["affiliation"] == "Active Inference Institute"
    assert creator["orcid"] == "0000-0001-6232-9096"
    assert codemeta["keywords"] == zenodo["keywords"] == _cff_keywords()
    assert codemeta["programmingLanguage"] == "Python"
    assert codemeta["softwareRequirements"] == "Python >=3.10"


def test_working_paper_doi_is_historical_not_current_version():
    preferred = _preferred_citation_block()
    assert re.search(rf'^\s+doi:\s*"{re.escape(WORKING_PAPER_DOI)}"\s*$', preferred, re.M)
    assert re.search(r'^\s+version:\s*"0\.3\.0"\s*$', preferred, re.M)
    assert re.search(r'^\s+date-released:\s*"2026-12-10"\s*$', preferred, re.M)
    assert f'value: "{FAMILY_DOI}"' in preferred
    assert not re.search(
        r"^  (?:version_doi|version_record|doi):", CONFIG.read_text(encoding="utf-8"), re.M
    )
    assert _config_value("publication", "archived_version") == "0.3.0"
    assert _config_value("publication", "archived_family_doi") == FAMILY_DOI
    assert _config_value("publication", "archived_version_doi") == WORKING_PAPER_DOI

    zenodo = _zenodo()
    codemeta = _codemeta()
    assert "doi" not in zenodo
    assert "10.5281" not in json.dumps(codemeta)
    assert codemeta["identifier"] == REPOSITORY
    doi_entries = {
        item["identifier"]: item
        for item in zenodo["related_identifiers"]
        if item["scheme"] == "doi"
    }
    assert set(doi_entries) == {WORKING_PAPER_DOI, FAMILY_DOI}
    assert all(item["relation"] == "references" for item in doi_entries.values())
    notes = zenodo["notes"]
    assert WORKING_PAPER_DOI in notes
    assert FAMILY_DOI in notes
    assert "0.3.0" in notes
    assert f"no DOI is claimed for {__version__}" in notes


def test_docs_index_lists_release_metadata_sidecars():
    docs_index = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    assert "../codemeta.json" in docs_index
    assert "../.zenodo.json" in docs_index
