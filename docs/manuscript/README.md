# Native manuscript sources

The Copper Line: Finite Resources, Explicit Bounds, and Visible Burdens. Daniel Ari Friedman, Active Inference Institute, ORCID 0000-0001-6232-9096. Source version 0.2.0, November 9, 2026. Authored prose CC-BY-4.0; code Apache-2.0.

The manuscript consists of `preamble.md` and numbered sections `00_abstract.md` through `06_conclusion.md`, then `99_references.md`, with `references.bib`. `config.yaml` follows the existing native manuscript configuration pattern and enables PDF/HTML/EPUB in en-US. The earlier 0.1.0 private GitHub Release is not a DOI deposit or evidence for this edition. The manuscript presents specification and synthetic examples, not an empirical validation study; native tool qualification has separate source-bound receipts.

## Prepare figures

Install the native package in the project environment with `python -m pip install .` and install librsvg so `rsvg-convert` is on `PATH`. Run from the project root.

```sh
python -m copper_line.figures examples/finite-time.json --as-of 2026-11-08 --output output/figures
```

The builder writes `copper-line-cover.svg/.png`, `copper-exposure.svg/.png`, real PNG provenance sidecars, and `figure_registry.json` schema 2.0. The report-value plate consumes the sole native evaluator. The cover is explicitly symbolic. Figure labels are `fig:copper-cover` and `fig:copper-exposure`; accessible descriptions travel in the figure registry. The configured cover image is `../../output/figures/copper-line-cover.png` relative to this directory.

## Render and validate locally

Use the pinned template in a separate checkout and install its [system prerequisites](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/START_HERE.md#step-0-install-prerequisites). Put a `pandoc-crossref` binary built for your Pandoc version on `PATH`. Run from the Copper project root after generating the figures.

```sh
project_checkout="$(pwd -P)"
render_parent="$(mktemp -d)"
git clone https://github.com/docxology/template.git "$render_parent/template"
cd "$render_parent/template"
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
mkdir -p projects/working
ln -s "$project_checkout" projects/working/copper_line
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/copper_line
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/copper_line
```

Open `output/pdf/copper_line_combined.pdf`, `output/web/index.html`, and `output/epub/copper_line_combined.epub` in the Copper checkout. Check the cover and the synthetic exposure example in the rendered files, including the example figure's alternative text in HTML and EPUB.

Keep `output/reports/validation_report.json` and `output/reports/rendered_provenance.json` with the local artifacts. Native package CI provides separate source and figure evidence. Publication or disclosure requires a separate owner-authorized workflow and review of the exact rendered files.
