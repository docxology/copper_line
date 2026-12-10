# Submit a dimensioned snapshot

## Records and dimensions

A frozen resource pool records an identity, resource description, unit, inclusive accounting-period start and end dates, nonnegative integer capacity, and source reference. A frozen entry records its identity, pool identity, exact unit and period, kind, quantity, attribution, optional bearer, contestation flag, source reference, and nullable declared authorization/commitment references. Quantity is either null or an integer band with a measured or estimated basis. Measured quantities require equal endpoints; estimated quantities explicitly declare finite lower and upper endpoints. Neither basis authenticates the observation.

Amounts use explicit integer quanta. Fractional hours must be expressed in a caller-declared finer unit such as minutes; the evaluator does not choose rounding or perform conversion. Booleans, floating-point numbers, negative values, reversed bounds, and measured unequal bounds are rejected. The JSON boundary rejects duplicate object fields and nonfinite numbers before declaration construction. All object shapes are exact; unsupported row fields cannot quietly alter accounting. Text must encode as valid UTF-8 without unpaired surrogate code points, so malformed Unicode fails as a declaration error rather than during hashing.

## Intake before arithmetic

The staged evaluator first validates the complete representable declaration. Malformed schema or amounts raise a declaration error; no optimistic numeric report is produced from the remaining rows. Well-shaped duplicate identities, unknown/ambiguous pool references, and unit or period mismatches are retained as semantic intake findings. The native reading becomes input-rejected and complete arithmetic is blocked globally. Unambiguous valid rows may still support explicitly partial subtotals. Every original row remains in the declaration and the ordered burden vector, even if it cannot enter arithmetic.

Identities compare exactly, including case and Unicode spelling. Distinct entry IDs sharing a descriptive source or commitment reference are not automatically deduplicated: references do not identify charges. Conversely, repeating an entry identity does not silently replace the first cost. Duplicate pools remain individually indexed and visibly ambiguous rather than selected by dictionary overwrite.

## Use, remaining commitments, and proposals

Recorded use and outstanding commitments enter exposure. An outstanding commitment is explicitly the **remaining** amount, excluding recorded use; Copper does not calculate it from a gross authorization. Proposals remain separately reported and enter exposure only in an explicit new declaration whose kind becomes commitment or use. Unknown proposals affect proposal completeness, not committed-exposure completeness.

An entry's bearer is an attribution surface, not a second charge. Attributed entries require a nonempty bearer reference. Unattributed or withheld entries require null bearer references, avoiding contradictory claims of protection with embedded identity. Contested entries continue to count when their dimensional quantities are usable. Missing authority, an unfavorable narrative, or a cancellation-looking reference cannot erase recorded use.

## Review dates and revision limits

The caller must supply an exact review date to `read_allocation(declaration, as_of=...)`. No ambient clock is read. This date identifies the reading; it does not filter, prorate, or convert a declared accounting period, even if that period lies before or after review. Revisions are new snapshots. Copper can preserve a snapshot in an archive, but cannot prove that a caller's next snapshot retained every previously used quantity or avoided double-counting. Conservation and completeness across caller-authored revisions remain input obligations, not verified invariants.

## Run a reading and retain its outputs

The standard-library Python package accepts strict JSON through `copper-line report INPUT --as-of YYYY-MM-DD` or a typed declaration through `read_allocation`. The report contains the declaration, diagnostics, capacity findings, burdens, review date, and contract identity. `archive` embeds the supported declaration and complete report, and `replay` reconstructs the report inside its producing contract. `envelope` retains the complete native status vector and a digest of the canonical native report. The CLI writes canonical UTF-8 JSON followed by one newline.
