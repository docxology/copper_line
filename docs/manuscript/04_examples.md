# Follow the finite-time example

The cases start from `examples/finite-time.json` and a review date of November 8, 2026. The declaration is synthetic. It gives a maintainer eight person-hours for the full November period, with two hours used and a separate commitment of five remaining hours. Adding 2 + 5 gives exposure [7, 7]. Subtracting from 8 gives signed headroom [1, 1]. The native state is `COPPER_WITHIN_DECLARED_LIMIT`. The two entries name the same synthetic role, while their numeric contribution comes from their separately declared amounts.

To reproduce C1, install the package and run `copper-line report examples/finite-time.json --as-of 2026-11-08`. The `archive`, `replay`, and `envelope` commands in the standalone guide preserve or bind that same native report. Run `uv run --no-sync pytest --no-cov tests/test_worked_cases.py` after the locked developer setup to execute the baseline and changed cases. The tests apply each change to the original fixture and compare the output with independently derived bounds.

## Change the amounts or dimensions

| Case | Change to C1 | Result in the November pool |
| --- | --- | --- |
| C2 | Add a separate remaining commitment of 3 person-hours | Complete exposure [10, 10], signed headroom [−2, −2], exceeded |
| C3 | Widen the original remaining band to [5, 7] in `examples/widened-time.json` | Complete exposure [7, 9], signed headroom [−1, 1], uncertain |
| C4 | Add one November cash pool and a December time pool in `examples/separate-pools.json` | November time stays at [7, 7] exposure and [1, 1] headroom |

In C4, the cash pool declares 4,000 U.S. cents of capacity, 500 used and 1,000 committed. It reads [1,500, 1,500] exposure and [2,500, 2,500] headroom. The December pool declares eight person-hours and one used. It reads [1, 1] exposure and [7, 7] headroom. The three comparisons remain separate even though both time pools use person-hours. The review date does not filter the December period out of the snapshot.

## Read attribution, intake, and unknowns

**C5.** Mark the remaining commitment contested, withhold its bearer, or do both. All three changes preserve the capacity finding, including [7, 7] exposure and [1, 1] headroom. The full report digest changes. The burden records retain the applicable contestation and null protected bearer, while the capacity state describes only the declared values.

**C6.** Submit both a person-minute row and a row ending December 1 against the November person-hour pool. Each row receives a dimension-mismatch diagnostic. The read is input-rejected and custody retains both rows. The admitted C1 rows still contribute known subtotal [7, 7] with null headroom. Duplicate entry identities and unknown pools are additional blocking controls. Malformed amounts, including `true`, `1.0`, a negative endpoint, a reversed band or an unequal measured band, fail strict declaration validation before any report is emitted. The native allocation and CLI tests exercise those controls.

**C7.** An unknown remaining commitment makes exposure incomplete. With two known person-hours, its known subtotal is [2, 2]. In `examples/unknown-commitment.json`, [9, 9] already exceeds capacity 8 despite the unknown remainder. Both outcomes have null headroom. Adding an unknown proposal to the original C1 declaration instead leaves exposure and headroom complete at [7, 7] and [1, 1] and marks only proposals incomplete.

## Check zero capacity and empty inputs

At zero capacity, [0, 0] is within with [0, 0] headroom. [0, 1] is uncertain with [−1, 0] headroom. [1, 1] is exceeded with [−1, −1] headroom. A pool with zero exposure rows reports no entries and null headroom. A declaration with no pools and no entries reports no allocation. The common envelope carries the read state, capacity vector and completeness fields.

![C1 exposure vector for eight person-hours of November capacity, seven hours of complete exposure, and one hour of signed headroom. Separate labels identify the capacity state and proposal completeness.](../../output/figures/copper-exposure.png){#fig:copper-exposure}

The cover follows C1 from pool declaration through included rows to the capacity evidence. The exposure figure shows the exact review date, full pool vector, and completeness labels. A partial reading uses a known-subtotal label and displays null headroom. The builder gets these values from the same native evaluator as the tests. The figure registry and raster sidecars identify the report and renderer used to make the images.
