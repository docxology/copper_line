# Changelog

## [Unreleased]

## [2026.12.29] (planned)

- Use calendar versions for new development. Cite this source by its exact
  Git revision and keep published editions under their original identifiers.

- Adopt the docxology public-repository documentation and verification surfaces:
  complete documentation index, generated API reference, real repository-standard
  check entry points, distribution manifest coverage for the root compliance
  files, and explicit local verification recipes. This source candidate
  remains untagged and asserts no new DOI.
- Extend archive structural validation to declaration-schema correspondence and
  report pool period ordering, and escape all Unicode whitespace scalars in
  displayed pool identities and units. The evaluator, native registry, and wire
  schemas are unchanged.

## 0.3.1 — 2026-12-24

Harden archive loading across fields: `load_archive` now requires the archive review date to equal the report's `as_of`, the archive declaration to equal the report declaration, the report subject to equal the declaration subject, and policy metadata (`line_id`, `native_version`, `report_schema`, `evaluator_version`, `registry_version`, `registry_digest`) to equal the report metadata. Consistent historical-policy archives still load structurally; replay still requires the exact current producing policy.

Escape backslashes, line breaks, tabs, and non-breaking spaces in displayed pool identities and units before SVG wrapping and XML emission so distinct declarations cannot collide after SVG whitespace handling. Accessible descriptions retain the full unwrapped display values.

Align version and metadata at 0.3.1, correct the canonical title in `LICENSE-PROSE` and the package docstring, reconcile `data/binding_declaration.json` content fields with the canonical family registry while retaining its pre-admission null stage and position, record the 0.3.0 release history, and align the maintenance gate list with CI and the standalone guide. Add `codemeta.json` and `.zenodo.json` release sidecars aligned with `CITATION.cff`, `pyproject.toml`, and the manuscript publication metadata, and verify the tracked manuscript SVG plates byte-for-byte against the native figure builder. The evaluator, native registry, and wire schemas are unchanged.

## 0.3.0

Qualify wheel and source-distribution consumers in separate dependency-free environments on Python 3.10–3.15. The standard-library probe checks installed-package custody, version consistency, declared finite-time arithmetic, both CLI entry paths, exact archive replay, and complete-report envelope identity outside the checkout.

The manuscript cases execute the original synthetic snapshot and targeted changes using the native evaluator. A worked graphical abstract shows how the declared pool and matching rows produce the reported exposure, and the report plate explicitly distinguishes a known subtotal from complete bounds.

The [December 10, 2026 working paper](https://doi.org/10.5281/zenodo.25069691) has its own edition DOI. See the [v0.3.0 GitHub release](https://github.com/docxology/copper_line/releases/tag/v0.3.0) for the software tag, assets, qualification, and release timestamp.

## 0.2.0 — GitHub release 2026-11-11

Parse and encode exact large JSON integers with local decimal chunks across native report, archive, replay, envelope, and figure paths, without changing the interpreter's conversion setting, substituting strings, or narrowing the integer domain. Ordinary canonical encodings and arithmetic semantics remain unchanged.

Wrap complete pool identities, units, and quantities at the existing figure font floor and grow the canvas rather than truncating text. Keep pool state, exposure completeness, and proposal completeness distinct; display inclusive accounting periods and retain full accessible descriptions.

Invalidate only builder-owned PNGs, raster sidecars, and the current figure registry when replacing a supported projection. Write the new registry last and remove partial raster claims on failure; SVG-only rebuilds cannot leave stale owned raster publication. Preserve unrelated files and leave the previous generation untouched when declaration or XML projection is refused. This is not a concurrent-reader or atomic-directory guarantee.

Native schemas and policy identifiers are unchanged. New figure bytes and current artifact generations do not relabel historical evidence or assert a new deposit.

## 0.1.0 — GitHub release 2026-11-09

Initial native source edition: frozen dimensioned resource declarations; strict non-coercing JSON intake; per-pool interval accounting of use plus explicitly remaining commitments; independent proposals; conservative unknown/duplicate/unit/period handling; entry-level attribution and contestation without consent or permission inference.

Adds the descriptive native rule registry, fully prefixed vocabulary and explicit Main binding; complete report/archive/replay with producing-contract and content identities; ten-field common envelope retaining the native vector; real argparse CLI; synthetic worked input; behavior tests; independent package/build/CI metadata; manuscript sources and deterministic native figure builder with real librsvg provenance.

Common-envelope pointers use bare hexadecimal SHA-256 compatible with Witness Register while retaining the complete native report identity. Figure export rejects XML-ineligible text before claiming artifacts, without narrowing the native JSON domain or silently rewriting declared identities.

The manuscript declares source-owned alternative text for its symbolic cover, so configured EPUB export can provide an accessible cover name rather than refusing a nameless image.

The synthetic finite-time input has been exercised through the native CLI report, archive, replay, and envelope paths: exposure [7,7], headroom [1,1], exact report/replay bytes, and complete-report SHA-256 envelope binding. These are reproducible calculations over synthetic declarations, not empirical allocation evidence.

## GitHub release history

| Source version | Publication (UTC) | Tagged commit | GitHub visibility at publication | Uploaded assets |
| --- | --- | --- | --- | ---: |
| [0.3.0](https://github.com/docxology/copper_line/releases/tag/v0.3.0) | 2026-12-10 20:40:54 | `760d3ad3defceada85ba4e98f99a86b019ed9c3f` | Public | 11 |
| [0.2.0](https://github.com/docxology/copper_line/releases/tag/v0.2.0) | 2026-11-11 03:26:23 | `4a3fc9766e02b8277b720f0b0acc9bbf74684660` | Private | 0 |
| [0.1.0](https://github.com/docxology/copper_line/releases/tag/v0.1.0) | 2026-11-09 03:12:24 | `143e91fd99220fef1652782dcc8d7d9405c15b58` | Private | 0 |

All three releases were ordinary releases. GitHub's generated source downloads belong to their respective tags, while uploaded release assets belong to the release record. A release entry documents source history and has its own citation identity; any manuscript archive requires a verified record.
