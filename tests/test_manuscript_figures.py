"""Tracked manuscript SVG plates and release sidecars must match their sources."""

from datetime import date
import json
from pathlib import Path

from copper_line import load_declaration, read_allocation
from copper_line.figures import native_svgs


ROOT = Path(__file__).resolve().parents[1]
DAY = date(2026, 11, 8)


def test_tracked_manuscript_svg_plates_match_generator():
    declaration = load_declaration((ROOT / "examples" / "finite-time.json").read_bytes())
    sources = native_svgs(read_allocation(declaration, as_of=DAY))
    figures_dir = ROOT / "docs" / "manuscript" / "figures"
    assert sorted(p.name for p in figures_dir.glob("*.svg")) == sorted(
        f"{figure_id}.svg" for figure_id in sources
    )
    for figure_id, (svg, _title, _caption, _label) in sources.items():
        tracked = figures_dir / f"{figure_id}.svg"
        assert tracked.read_bytes() == svg.encode("utf-8"), figure_id


def test_release_sidecars_match_package_version():
    version = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"]
    codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{version}"' in pyproject
    assert codemeta["version"] == version
    assert codemeta["identifier"] == "https://doi.org/10.5281/zenodo.25069690"
