# Check bounds and bind the complete report

## Complete and partial exposure

For pool p, let E_p be the unambiguous, dimension-matching recorded-use and remaining-commitment entries. For each quantified entry i, the caller supplies integer bounds l_i and u_i with 0 ≤ l_i ≤ u_i. The known subtotals are

$$L_p = \sum_{i\in E_p,\ q_i\ne\mathrm{null}} l_i,\qquad U_p = \sum_{i\in E_p,\ q_i\ne\mathrm{null}} u_i.$$

Let B denote blocking structural intake anywhere in the declaration, and M_p the unquantified exposure entries in this pool. Exposure completeness is

$$C_p = \neg B\ \land\ (M_p=\varnothing).$$

If C_p is false, U_p is a **known subtotal**, not a finite upper bound on total exposure. Additional unknown nonnegative quantities cannot invalidate a known lower-bound exceedance proof. Structural ambiguity cannot justify adding a row with an unknown identity/dimension to a particular pool's lower bound; only unambiguous valid rows support that proof.

The implemented pool-state precedence is:

1. L_p > capacity_p: `COPPER_LIMIT_EXCEEDED`, even with additional unknown exposure.
2. Otherwise not C_p: `COPPER_EXPOSURE_INCOMPLETE`.
3. Otherwise E_p empty: `COPPER_NO_ENTRIES`.
4. Otherwise U_p > capacity_p: `COPPER_LIMIT_UNCERTAIN`.
5. Otherwise: `COPPER_WITHIN_DECLARED_LIMIT`.

Thus equality at the upper endpoint is within, while equality only at the lower endpoint with upper above capacity is uncertain. A quantified zero exposure is a real supplied entry, distinct from no exposure rows. An empty declaration has `COPPER_NO_ALLOCATION`, never a within-limit verdict. A declaration with any blocking structural intake has `COPPER_INPUT_REJECTED` even if one pool separately supports a lower-bound exceedance. There is no aggregate allocation-success score.

For complete, nonempty exposure, signed headroom is

$$H_p=[capacity_p-U_p,\ capacity_p-L_p].$$

Its negative endpoints are retained. Incomplete or absent exposure has null headroom; Copper does not invent zero or an unbounded JSON number. Proposal bounds are summed separately over valid proposal entries, with independent completeness. A null proposal leaves exposure unchanged but makes proposal completeness false. No operation combines different pools, even those with identical unit labels. Interval summation makes no probability or independence assumption; the truth and quality of bounds remain unverified.

For capacity 8, complete exposure [7, 9] gives headroom [−1, 1] because the largest possible exposure yields the least headroom. A known subtotal [9, 9] plus an unknown commitment proves exceedance because every admissible amount for that commitment is nonnegative. The subtotal's upper endpoint still bounds only the quantified rows, so both headroom endpoints are null. A separate unknown proposal leaves [7, 7] exposure and [1, 1] headroom in the baseline unchanged. The C3 and C7 executable controls exercise these cases.

## Reports and reproducible identities

The full native report retains declaration, ordered intake, every per-pool capacity finding, every entry-level burden finding, review date, read state, arithmetic completeness, nonclaims, and exact native/schema/evaluator/registry identities. Presentation layers do not reimplement state selection. CLI, figures, archives and envelopes project this one result.

Let J(x) be compact JSON with sorted object keys, input-order arrays, no nonfinite/floating values, and valid UTF-8 text. Let h(x) = SHA256(UTF8(J(x))). The registry digest is h of the complete ordered descriptive rule rows. The declaration digest is h of the complete supported declaration projection. The report identity is

$$d_R=h(\text{complete native report}),$$

not a favorable pool projection. The common-envelope `report_ref` is the bare 64-character lowercase hexadecimal representation of d_R, without a URI prefix. An attribution/contestation change therefore changes report identity even if numeric exposure is unchanged. The archive digest covers the entire archive except its own digest field.

Loading an archive checks exact shapes, content hashes, and cross-field consistency between the review date, declaration, subject, policy metadata, and report. Explicit replay additionally requires the exact producing native/schema/evaluator/registry policy, reevaluates at the stored date, rebuilds the complete archive, and compares canonical correspondence. Rehashing a changed report cannot make it correspond to an unchanged declaration. A fully self-consistent rewritten declaration is still possible: digests establish content identity, not signed historical authenticity, source truth, or custody. No reference is fetched and no publication authority follows.
