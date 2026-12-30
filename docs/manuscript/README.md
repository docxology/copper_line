# Native manuscript sources

*Reading Declared Resource Use and Commitments with Copper Line*. Daniel Ari Friedman, Active Inference Institute, ORCID 0000-0001-6232-9096. Working paper version 0.3.0, December 10, 2026. Authored prose and original figure designs are CC BY 4.0. Code is Apache-2.0.

The published v0.3.0 cover cites the [publication family](https://doi.org/10.5281/zenodo.25069690), following Template’s convention of deriving the concept DOI from Zenodo’s parent record ID. The [version DOI](https://doi.org/10.5281/zenodo.25069691) identifies that edition. Its record remains in the archived metadata. Cite development builds by repository and exact source revision. The [v0.3.0 GitHub release](https://github.com/docxology/copper_line/releases/tag/v0.3.0) identifies the tagged software and its release date.

The manuscript consists of `preamble.md` and numbered sections `00_abstract.md` through `06_conclusion.md`, then `99_references.md`, with `references.bib`. `config.yaml` enables PDF, HTML, and EPUB in en-US. The [release history](../../CHANGELOG.md#github-release-history) records the public 0.3.0 release and the earlier private 0.1.0 and 0.2.0 source releases. The manuscript presents the specification and synthetic controls. Exact-source native qualification and Template builds have separate receipts.

## Generate figures and worked reports

Install the native package in the project environment with `python -m pip install .` and install librsvg so `rsvg-convert` is on `PATH`. Run these steps in one shell from a clean checkout of the reviewed commit. A private local clone provides the tracked inputs for Template provenance without changing the source checkout.

```sh
render_parent="$(mktemp -d)"
project_checkout="$render_parent/copper_line"
git clone --no-hardlinks --no-tags . "$project_checkout"
mkdir -p "$project_checkout/output/data"
python -m copper_line.figures examples/finite-time.json --as-of 2026-11-08 --output "$project_checkout/output/figures"
for example in finite-time widened-time separate-pools unknown-commitment; do
  python -m copper_line report "examples/$example.json" --as-of 2026-11-08 \
    --output "$project_checkout/output/data/copper-$example.report.json"
done
```

The builder writes `copper-line-cover.svg/.png`, `copper-exposure.svg/.png`, real PNG provenance sidecars, and `figure_registry.json` schema 2.0. Both plates consume the native report for `examples/finite-time.json`. The graphical abstract follows the first pool through input, arithmetic, and output. The report plate presents every pool's capacity finding, with labels for known subtotals and completeness. Figure labels are `fig:copper-cover` and `fig:copper-exposure`. The registry records descriptions, and `config.yaml` supplies the C1 cover's alternative text.

A clean checkout includes the [cover](figures/copper-line-cover.svg) and [exposure figure](figures/copper-exposure.svg) as disclosure-reviewed synthetic SVG plates. Template uses the locally generated cover PNG in the PDF. Those tracked SVGs are exact builder output for the synthetic fixture; no native report, registry, PNG, or provenance file is committed. Rebuilding the full-resolution PNGs in `output/figures` remains part of publication preparation. The CLI-generated reports in `output/data` supply the worked numbers to the Template evidence registry and use the same inputs as the native case tests.

## Prepare the publication figures

The source pages use tracked SVGs so they remain readable on GitHub. The
native figure registry names PNGs. From the project root, prepare a fresh
render copy using the registry filenames and verify both sets of hashes.
Template reads the cover from the project configuration. Only the temporary
copy points to the generated PNG. The checked-in configuration and source
pages keep their local SVG links.

```sh
python - "$project_checkout" <<'PYTHON'
from pathlib import Path
import hashlib
import json
import sys

project = Path(sys.argv[1])
source = project / "docs/manuscript"
output = project / "output/manuscript"
figures = project / "output/figures"
registry = json.loads((figures / "figure_registry.json").read_text(encoding="utf-8"))
output.mkdir(parents=True, exist_ok=True)
paths = {}
for entry in registry["figures"]:
    png = figures / entry["filename"]
    svg = source / "figures" / png.with_suffix(".svg").name
    for path, key in ((png, "png_sha256"), (svg, "svg_sha256")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry[key]:
            raise SystemExit(f"Regenerate and review the synthetic plate {path}")
    paths[f"figures/{svg.name}"] = f"../../output/figures/{png.name}"

files = sorted(source.glob("[0-9][0-9]_*.md"))
files += [source / name for name in ("preamble.md", "references.bib", "config.yaml")]
for path in files:
    text = path.read_text(encoding="utf-8")
    for original, rendered in paths.items():
        text = text.replace(original, rendered)
    (output / path.name).write_text(text, encoding="utf-8")
    if path.name == "config.yaml":
        path.write_text(text, encoding="utf-8")
PYTHON
```

## Render and validate locally

Use the pinned template in a separate checkout and install its [system prerequisites](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/START_HERE.md#step-0-install-prerequisites). Put a `pandoc-crossref` binary built for your Pandoc version on `PATH`. Run from the Copper project root after generating the figures and worked reports.

```sh
git clone https://github.com/docxology/template.git "$render_parent/template"
cd "$render_parent/template"
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
mkdir -p projects/working
ln -s "$project_checkout" projects/working/copper_line
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/copper_line
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/copper_line
```

Open `output/pdf/copper_line_combined.pdf`, `output/web/index.html`, and `output/epub/copper_line_combined.epub` under `$project_checkout`. Check the cover and the synthetic exposure example in the rendered files, including the example figure's alternative text in HTML and EPUB.

Keep `output/reports/validation_report.json` and `output/reports/rendered_provenance.json` with the local artifacts. Native package CI provides separate source and figure evidence. Publication or disclosure requires a separate owner-authorized workflow and review of the exact rendered files.
