# Wire contracts — Copper

These are native exact-shape schemas, implemented by explicit validators, not permissive interchange objects. All listed object fields are required; unknown fields reject input. Arrays preserve order. Strings must encode as UTF-8 without unpaired surrogates. Identifiers/references/units are nonempty and case-sensitive without Unicode normalization. Duplicate JSON object keys, booleans in numeric fields, floats/exponents, NaN/Infinity, negative quantities, and coercion are rejected. The typed API enforces the same declaration domain.

Native integers have no decimal-digit magnitude bound. Copper parses integer tokens, emits canonical integer tokens, and displays figure quantities with a local lossless decimal codec rather than changing the interpreter's process-wide conversion limit. Input capacities and quantity bounds remain nonnegative; report headroom may be negative. Numbers are never substituted with marker strings or tagged objects. Arithmetic, complete report digests, archives, replay, and envelopes retain the same exact integer values even when a sum has more decimal digits than any input. Consumers must use a lossless integer JSON decoder for this domain; a default decoder with its own digit ceiling may refuse otherwise valid native output.

## `copper.allocation/1.0`

Top-level fields: `schema_version` (literal), `subject_id` (text), `pools` (array), `entries` (array).

Each pool: `pool_id`, `resource`, `unit`, `period_start`, `period_end`, `capacity`, `source_ref`. The dates use exact YYYY-MM-DD, endpoints inclusive; start ≤ end. Capacity is a nonnegative integer in the declared unit and period. No conversion/proration follows from the review date.

Each entry: `entry_id`, `pool_id`, `unit`, `period_start`, `period_end`, `kind`, `quantity`, `bearer_ref`, `attribution`, `contested`, `source_ref`, `commitment_ref`, `authorization_ref`. The final two refs are nullable text, explicitly present in JSON even though typed constructors default to None. Quantity is null or exactly `{lower, upper, basis}`. Bounds are nonnegative integers with lower ≤ upper. Basis is `COPPER_MEASURED` (requires equality) or `COPPER_ESTIMATED`. Kind is `COPPER_RECORDED_USE`, `COPPER_OUTSTANDING_COMMITMENT`, or `COPPER_PROPOSAL`. Attribution is `COPPER_ATTRIBUTED` with a nonempty bearer, or `COPPER_UNATTRIBUTED` / `COPPER_ATTRIBUTION_WITHHELD` with null bearer. Contested is a JSON boolean. Source reference is required text; its truth is not established.

Duplicate pool/entry identities, unknown/ambiguous pools, and exact unit/period mismatch are representable declarations, but block complete arithmetic globally and set read state `COPPER_INPUT_REJECTED`. They are not silently discarded rows. Every entry remains in the declaration and burden vector, including proposals. Malformed row shape/kind/amount rejects the entire input with `DeclarationError`; there is no successful subtotal over surviving malformed rows. This distinction separates schema rejection from retained semantically unavailable arithmetic.

## `copper.report/1.0`

Fields: `schema_version`, `line_id` (`copper_line`), `native_version`, `evaluator_version`, `registry_version`, `registry_digest`, `subject_id`, `as_of`, `read_state`, `complete`, `declaration`, `intake`, `pools`, `burdens`, `scope_and_nonclaims`.

`read_state` is `COPPER_READ`, `COPPER_INPUT_REJECTED`, or `COPPER_NO_ALLOCATION`. `complete` means every pool's exposure arithmetic is complete and structural intake is not blocking; it does not mean any exposure exists, attribution is known, sources are truthful, or the result is favorable. Empty/proposal-only states therefore remain explicit even if arithmetic completeness is true. It is not a success flag.

Intake rows have exactly `code`, `location`, `detail`, `blocks_complete_arithmetic`. Codes: `COPPER_DUPLICATE_POOL`, `COPPER_DUPLICATE_ENTRY`, `COPPER_UNKNOWN_POOL`, `COPPER_DIMENSION_MISMATCH`, `COPPER_UNQUANTIFIED`. Null quantity alone is a nonblocking intake item; affected exposure completeness is separately false.

Pool findings have exactly: `pool_index`, `pool_id`, `capacity`, `unit`, `period_start`, `period_end`, `state`, `complete`, `exposure_entry_ids`, `known_exposure_lower`, `known_exposure_upper`, `headroom_lower`, `headroom_upper`, `proposal_entry_ids`, `known_proposal_lower`, `known_proposal_upper`, `proposals_complete`, `unquantified_entry_ids`. Known subtotals exclude structurally unusable or unknown quantities; `complete=false` forbids interpreting the known upper subtotal as total upper exposure. Only unambiguous rows support a known lower-bound exceedance proof. Headroom is signed complete interval or null. States: `COPPER_LIMIT_EXCEEDED`, `COPPER_EXPOSURE_INCOMPLETE`, `COPPER_NO_ENTRIES`, `COPPER_LIMIT_UNCERTAIN`, `COPPER_WITHIN_DECLARED_LIMIT`, in that precedence order.

Burden rows have exactly: `entry_index`, `entry_id`, `pool_id`, `kind`, `quantity`, `attribution`, `bearer_ref`, `contested`, `source_ref`, `commitment_ref`, `authorization_ref`. They retain every entry and are not additional charges. The full declaration retains dimensional data and all original supported values.

## `copper.archive/1.0`

Fields: `schema_version`, `policy`, `review_date`, `declaration`, `declaration_digest`, `report`, `report_digest`, `archive_digest`. Policy fields: `line_id`, `native_version`, `declaration_schema`, `report_schema`, `evaluator_version`, `registry_version`, `registry_digest`, `registry` (ordered rows of `rule_id`, `stage`, `requirement`). No arbitrary custom policy is executable.

Each digest is lowercase full SHA-256 of canonical UTF-8 JSON. Declaration/report digests cover their entire named objects. Archive digest covers the entire archive except `archive_digest`. Supported-input losslessness means all accepted native values, including nulls, duplicates, rejected semantic rows, source references, ordering, intake, complete report and exact effective policy survive; insignificant JSON whitespace/key order are not archived original bytes. Malformed JSON/schema has no supported archive and fails explicitly.

Loading validates exact shapes, types, all content hashes, and cross-field consistency: the review date must equal the report `as_of`, archive and report declarations must agree, report subject must equal declaration subject, and policy metadata must equal report metadata. It does not establish computational correspondence. Explicit replay requires the exact current producing native/schema/evaluator/registry policy, reruns the sole evaluator at the stored explicit review date, and compares the entire reconstructed archive canonically. A forged report with recalculated hashes still fails replay unless it actually corresponds to a fully changed declaration. A self-consistent rewritten declaration/archive is not independently authentic; content IDs do not sign history or truth. Incompatible producer policies fail without silent migration.

## `line.report-envelope/1.0`

Exactly ten fields: `schema_version`, `line_id`, `subject_id`, `review_date`, `registry_version`, `registry_digest`, `native_status`, `report_ref`, `source_snapshot_refs`, `scope_and_nonclaims`.

`native_status` is an opaque strict-JSON object with `read_state`, `complete`, `pools`, `intake`, and `burdens` from the complete native report. Thus empty, unknown, blocking, and unfavorable readings cannot collapse to a scalar success or indistinguishable empty vectors. `registry_digest` and `report_ref` are bare 64-character lowercase hexadecimal SHA-256. The latter binds the full canonical report, not a pool-only projection, and has no URI prefix. Source refs are an array of caller-declared nonempty strings and may be empty for an explicit disclosure-reviewed synthetic export. The exporter checks native correspondence, but neither authenticates refs nor performs privacy review. Nonclaims accompany the vector unchanged.
