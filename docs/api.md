# Public API — Copper

The package root exports `__version__`, `COPPER_RULES` (tuple of frozen `CopperRule`), `registry_digest(registry=COPPER_RULES)`, and `LINE_SET_BINDING`. The binding descriptor has schema `line-set-binding/1` and exactly the `schema`, `vocabulary_enums`, `registry`, and `digest` fields. The ten-field `data/binding_declaration.json` retains the original standalone admission proposal with canonical content fields and null stage/position. Current family membership and positions are owned by Main's live registry, not this proposal.

All six public Enum classes are root exports: `CopperEntryKind`, `CopperBasis`, `CopperAttribution`, `CopperReadState`, `CopperCapacityState`, and `CopperIntakeCode`. Every member name/value starts `COPPER_`, without aliases. Their complete definitions are in `model.py`.

## Typed declaration

Frozen records:

- `ResourcePool(pool_id, resource, unit, period_start, period_end, capacity, source_ref)`.
- `QuantityBand(lower, upper, basis)`; `basis` is measured exact or estimated bounds.
- `ResourceEntry(entry_id, pool_id, unit, period_start, period_end, kind, quantity, bearer_ref, attribution, contested, source_ref, commitment_ref=None, authorization_ref=None)`.
- `AllocationDeclaration(subject_id, pools, entries)` with tuples, not mutable lists.

Dates are exact `datetime.date`, not datetime subclasses or date strings in the typed API. Amounts are nonnegative `int`, excluding bool; types are validated when read, not by dataclass construction. References and identities are nonempty UTF-8 text with exact, case-sensitive equality; no normalization, conversion, or dereferencing. Period endpoints are inclusive and must be ordered. A bearer is required only for attributed entries; withheld/unattributed entries require a null bearer. Unknown quantity is `None`.

```python
from datetime import date
from pathlib import Path
from copper_line import load_declaration, read_allocation, report_to_data

declaration = load_declaration(Path("examples/finite-time.json").read_bytes())
report = read_allocation(declaration, as_of=date(2026, 11, 8))
data = report_to_data(report)
```

`read_allocation(declaration, *, as_of)` is the only status/arithmetic implementation. It raises `DeclarationError` for malformed quantities/schema or configuration. Well-shaped structural inconsistencies retain every declaration row and produce blocking intake. It accepts no custom registry/evaluator argument. `registry_digest(registry)` can identify other descriptive rule tuples but does not make them executable policy.

## Complete report

`CopperReport` retains subject, review date, native read state, complete declaration, ordered `IntakeFinding` tuple, ordered `CapacityFinding` tuple (including pool index for ambiguous identities), and ordered entry-level `BurdenFinding` tuple. Output preserves input order. Findings separate known lower/upper subtotals, exposure completeness, proposal completeness, unknown exposure identities, and signed headroom. Headroom is null for incomplete exposure or no exposure rows; it never substitutes a finite upper bound for unknown exposure.

`report_to_data(report)` projects all fields plus exact producing-contract identities and nonclaims to strict JSON primitives. `report_digest(report)` binds that complete projection. Low-level projection is not an authenticity check for a manually forged dataclass. `archive_report` and `report_envelope` recompute native correspondence before exporting.

## Serialization, archive, envelope

- `strict_json_loads(text_or_bytes)` rejects duplicate fields, floats, nonfinite values, invalid UTF-8 and surrogate code points. It returns only the native JSON primitive domain. Integer tokens are parsed losslessly with a local decimal codec, including magnitudes beyond the interpreter's decimal-string conversion ceiling; process-wide conversion settings are not changed.
- `declaration_from_data(value)` validates exact declaration shapes; `load_declaration(payload)` composes strict parsing with shape validation.
- `declaration_to_data(declaration)` projects supported typed input; the evaluator revalidates this through the same schema.
- `canonical_json(value)` sorts object keys, preserves array order, uses compact separators and real UTF-8 text, with no trailing newline. Integers remain JSON numbers, never tagged objects or strings, with no decimal-digit bound imposed by Copper. Ordinary canonical bytes are unchanged. `content_digest(value)` is SHA-256 of those UTF-8 bytes. Use these native seams rather than a default `json.loads`/`json.dumps` round trip when retaining large integers.
- `archive_report(report)` returns the native lossless archive. `load_archive(payload)` validates shape, content hashes, and cross-field consistency between the review date, declaration, subject, policy metadata, and report without asserting replay or truth. `replay_archive(payload)` additionally checks producing-policy compatibility and recomputes the full archive correspondence; it returns `CopperReport`.
- `report_envelope(report, *, source_snapshot_refs=())` returns the ten-field local common envelope. Snapshot refs must be a tuple of nonempty strings, possibly empty. `registry_digest` and `report_ref` are bare 64-character lowercase hexadecimal SHA-256; the report pointer binds the complete canonical report without a URI prefix. Native status includes read state, completeness, all per-pool findings, intake, and burden vector. Export never scores permission or authenticates references.

The native figure exporter rejects XML 1.0-ineligible text with `ValueError` before writing SVGs or a successful figure registry. Such strings may remain supported native JSON; figure export never silently rewrites their identities.

`copper_line.figures.build_all(output_dir, *, declaration, as_of, rasterize=True)` derives SVGs from the sole native reading. Pool identity and unit are displayed with reversible escapes for backslash, CR/LF/TAB, and every other Unicode whitespace scalar before wrapping and XML emission; exact decimal quantities and inclusive period are retained in full. XML 1.0-ineligible text is rejected before display escaping. Text wraps at a fixed readable font size and the canvas grows vertically; state, exposure completeness, and proposal completeness have independent labeled lines. The accessible description also retains the unwrapped display values. Null headroom is shown as `null`, not zero.

Generation owns only the fixed figure basenames and `figure_registry.json` in its output directory. Once a supported SVG projection is ready, rebuilding invalidates the previous registry, owned PNGs, and raster sidecars. SVG-only success leaves no owned raster publication; a failed raster generation likewise leaves no owned PNG/sidecar or success registry. Unrelated files survive. The registry is written only after every requested figure completes. This is not an atomic directory swap or a concurrent-reader guarantee. Invalid declarations or XML-ineligible text fail before replacing an existing generation.

See [schema](schema.md) for wire fields and [nonclaims](nonclaims.md) for boundaries. Native evaluation, JSON, and SVG projection are deterministic over supplied supported input and explicit review date; none reads a clock or opens a referenced resource. Raster generation invokes the explicitly selected real renderer and records its environment-dependent provenance; portable PNG byte identity is not claimed.
