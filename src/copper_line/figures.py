"""Deterministic native SVG plates and genuine librsvg raster provenance.

No rendering occurs on import. Raster byte identity requires identical external
libraries, fonts and environment; the sidecar does not authenticate observations.
"""

from __future__ import annotations
import argparse
import hashlib
from html import escape
from itertools import chain
import os
from pathlib import Path
import platform
import shutil
import subprocess
import unicodedata
from .codec import canonical_json, content_digest, exact_date, load_declaration
from .evaluator import read_allocation
from .registry import __version__, registry_digest
from .report import report_to_data

COVER_ID = "copper-line-cover"
WRAP_COLUMNS = 64


def _wrapped_lines(value: str) -> list[str]:
    """Retain every character; reserve two columns for wide Unicode glyphs."""
    chunks: list[str] = []
    start = 0
    columns = 0
    for index, character in enumerate(value):
        width = 2 if unicodedata.east_asian_width(character) in ("W", "F") else 1
        if columns + width > WRAP_COLUMNS:
            chunks.append(value[start:index])
            start = index
            columns = 0
        columns += width
    chunks.append(value[start:])
    return chunks


def _xml_text(value: str) -> str:
    return escape(value).replace("\r", "&#13;")


def _svg(title: str, description: str, lines: list[str]) -> str:
    for value in chain((title, description), lines):
        for character in value:
            point = ord(character)
            if (
                point in (0x9, 0xA, 0xD)
                or 0x20 <= point <= 0xD7FF
                or 0xE000 <= point <= 0xFFFD
                or 0x10000 <= point <= 0x10FFFF
            ):
                continue
            raise ValueError("SVG export requires XML 1.0-compatible text")
    wrapped = [_wrapped_lines(line) for line in lines]
    height = max(360, 150 + 30 * sum(map(len, wrapped)))
    body: list[str] = []
    row = 0
    for index, chunks in enumerate(wrapped):
        spans = []
        for chunk in chunks:
            spans.append(f'<tspan x="48" y="{140 + row * 30}">{_xml_text(chunk)}</tspan>')
            row += 1
        body.append(
            f'<text data-line="{index}" font-size="17" xml:space="preserve">'
            + "".join(spans)
            + "</text>"
        )
    accessible = description + "\n" + "\n".join(lines)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title description">'
        f'<title id="title">{_xml_text(title)}</title><desc id="description">{_xml_text(accessible)}</desc>'
        f'<rect width="1200" height="{height}" fill="#fffaf5"/>'
        f'<rect x="18" y="18" width="1164" height="{height - 36}" fill="none" stroke="#452c20" stroke-width="3"/>'
        f'<g fill="#302018" font-family="monospace"><text x="48" y="76" font-size="32">{_xml_text(title)}</text>{"".join(body)}</g></svg>\n'
    )


def native_svgs(report) -> dict[str, tuple[str, str, str, str]]:
    native = report_to_data(report)
    caption = "Synthetic or caller-declared snapshot, not an observed allocation. Known subtotals and completeness are shown separately; no cross-pool total."
    lines = [
        f"Review date: {native['as_of']}",
        f"Read state: {native['read_state']}",
        f"Arithmetic complete: {str(native['complete']).lower()}",
    ]
    for p in native["pools"]:
        lines.extend(
            [
                f"Pool: {p['pool_id']}",
                f"State: {p['state']}",
                f"Exposure complete: {str(p['complete']).lower()}",
                f"Unit: {p['unit']}",
                f"Accounting period (inclusive): {p['period_start']} to {p['period_end']}",
                f"Capacity: {canonical_json(p['capacity'])}",
                f"Known exposure [{canonical_json(p['known_exposure_lower'])}, {canonical_json(p['known_exposure_upper'])}]",
                f"Headroom [{canonical_json(p['headroom_lower'])}, {canonical_json(p['headroom_upper'])}]",
                f"Known proposals [{canonical_json(p['known_proposal_lower'])}, {canonical_json(p['known_proposal_upper'])}]",
                f"Proposals complete: {str(p['proposals_complete']).lower()}",
            ]
        )
    if not native["pools"]:
        lines.append("No declared resource pools; no within-limit claim.")
    cover_caption = "Symbolic cover: outlined compartments represent separate resource pools, not measured amounts or a favorable result."
    cover = _svg(
        "The Copper Line",
        cover_caption,
        [
            "Finite resources. Explicit bounds. Visible burdens.",
            "Each pool keeps its own unit and accounting period.",
            "Use + remaining commitments | proposals separate",
            f"Version {__version__} — symbolic cover, not measured outcomes",
        ],
    )
    compartments = (
        '<g fill="none" stroke="#452c20" stroke-width="2">'
        '<rect x="48" y="280" width="500" height="50"/>'
        '<rect x="620" y="280" width="500" height="50" stroke-dasharray="8 4"/></g>'
        '<g font-family="sans-serif" font-size="17" fill="#302018">'
        '<text x="65" y="312">Pool A: its own unit and period</text>'
        '<text x="637" y="312">Pool B: never netted with A</text></g>'
    )
    cover = cover.removesuffix("</svg>\n") + compartments + "</svg>\n"
    return {
        COVER_ID: (cover, "The Copper Line", cover_caption, "fig:copper-cover"),
        "copper-exposure": (
            _svg("Copper: native exposure vector", caption, lines),
            "Native exposure vector",
            caption,
            "fig:copper-exposure",
        ),
    }


def _invalidate_rasters(output_dir: Path, figure_ids) -> None:
    (output_dir / "figure_registry.json").unlink(missing_ok=True)
    for figure_id in figure_ids:
        for suffix in (".png", ".provenance.json"):
            (output_dir / (figure_id + suffix)).unlink(missing_ok=True)


def build_all(output_dir: Path, *, declaration, as_of, rasterize: bool = True) -> dict:
    """Replace owned figures; only a complete generation receives a registry."""
    report = read_allocation(declaration, as_of=as_of)
    native = report_to_data(report)
    sources = native_svgs(report)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    _invalidate_rasters(output_dir, sources)
    try:
        return _write_figures(output_dir, native, sources, rasterize=rasterize)
    except BaseException:
        # Never leave a partial raster generation usable at the fixed PNG paths.
        _invalidate_rasters(output_dir, sources)
        raise


def _write_figures(output_dir: Path, native, sources, *, rasterize: bool) -> dict:
    converter = None
    renderer = None
    if rasterize:
        requested = os.environ.get("COPPER_LINE_RSVG_CONVERT", "rsvg-convert")
        converter = shutil.which(requested)
        if converter is None:
            raise RuntimeError(
                "Install librsvg (brew install librsvg; apt-get install librsvg2-bin), or set COPPER_LINE_RSVG_CONVERT to its real executable"
            )
        version = subprocess.run(
            [converter, "--version"], check=True, capture_output=True, text=True
        ).stdout.strip()
        renderer = {
            "path": str(Path(converter).resolve()),
            "version": version,
            "executable_sha256": hashlib.sha256(Path(converter).read_bytes()).hexdigest(),
        }
    entries = []
    for figure_id, (svg, title, caption, label) in sources.items():
        svg_path = output_dir / f"{figure_id}.svg"
        svg_path.write_bytes(svg.encode("utf-8"))
        entry = {
            "figure_id": figure_id,
            "label": label,
            "title": title,
            "caption": caption,
            "alt_text": caption,
            "filename": svg_path.name,
            "bytes": svg_path.stat().st_size,
            "format": "deterministic SVG",
            "source": "copper_line native report; cover explicitly symbolic",
            "generated_by": "copper_line.figures.build_all",
            "svg_sha256": hashlib.sha256(svg_path.read_bytes()).hexdigest(),
            "report_digest": content_digest(native),
        }
        if converter is not None:
            png_path = output_dir / f"{figure_id}.png"
            subprocess.run([converter, str(svg_path), "--output", str(png_path)], check=True)
            png = png_path.read_bytes()
            if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError("librsvg did not produce a PNG")
            provenance = {
                "schema_version": "copper.raster-provenance/1.0",
                "renderer": renderer,
                "platform": platform.platform(),
                "python": platform.python_version(),
                "environment": {
                    key: os.environ.get(key)
                    for key in ("LANG", "LC_ALL", "FONTCONFIG_FILE", "FONTCONFIG_PATH")
                },
                "svg_sha256": entry["svg_sha256"],
                "png_sha256": hashlib.sha256(png).hexdigest(),
                "report_digest": content_digest(native),
                "registry_digest": registry_digest(),
                "reproduction_boundary": "Same renderer, libraries, fonts and environment required; no portable PNG byte identity or measurement authenticity claimed",
            }
            sidecar = output_dir / f"{figure_id}.provenance.json"
            sidecar.write_text(canonical_json(provenance) + "\n", encoding="utf-8")
            entry.update(
                {
                    "filename": png_path.name,
                    "bytes": len(png),
                    "format": "PNG with renderer provenance",
                    "png_sha256": provenance["png_sha256"],
                    "raster_provenance": sidecar.name,
                }
            )
        entries.append(entry)
    registry = {
        "schema_version": "2.0",
        "package_version": __version__,
        "registry_digest": registry_digest(),
        "native_report_digest": content_digest(native),
        "figures": entries,
        "cover": dict(next(e for e in entries if e["figure_id"] == COVER_ID)),
    }
    (output_dir / "figure_registry.json").write_text(
        canonical_json(registry) + "\n", encoding="utf-8"
    )
    return registry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--output", type=Path, default=Path("output/figures"))
    parser.add_argument(
        "--svg-only",
        action="store_true",
        help="emit honest SVG-only registry; no PNG/provenance claim",
    )
    args = parser.parse_args(argv)
    build_all(
        args.output,
        declaration=load_declaration(args.input.read_bytes()),
        as_of=exact_date(args.as_of, "as_of"),
        rasterize=not args.svg_only,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
