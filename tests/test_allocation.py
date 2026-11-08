from dataclasses import replace
from datetime import date
import unittest

from copper_line import (
    AllocationDeclaration,
    CopperAttribution as A,
    CopperBasis as B,
    CopperCapacityState as S,
    CopperEntryKind as K,
    CopperReadState as R,
    DeclarationError,
    QuantityBand,
    ResourceEntry,
    ResourcePool,
    read_allocation,
)

DAY = date(2026, 11, 8)
START, END = date(2026, 11, 1), date(2026, 11, 30)


def pool(**changes):
    return replace(
        ResourcePool("time", "maintainer time", "person-hour", START, END, 8, "synthetic:capacity"),
        **changes,
    )


def entry(identity="use", lower=2, upper=2, **changes):
    return replace(
        ResourceEntry(
            identity,
            "time",
            "person-hour",
            START,
            END,
            K.COPPER_RECORDED_USE,
            QuantityBand(lower, upper, B.COPPER_MEASURED if lower == upper else B.COPPER_ESTIMATED),
            "synthetic:role",
            A.COPPER_ATTRIBUTED,
            False,
            "synthetic:source",
        ),
        **changes,
    )


def declaration(entries=None, pools=None):
    return AllocationDeclaration(
        "synthetic:subject",
        (pool(),) if pools is None else pools,
        (entry(), entry("remaining", 5, 5, kind=K.COPPER_OUTSTANDING_COMMITMENT))
        if entries is None
        else entries,
    )


def read(value):
    return read_allocation(value, as_of=DAY)


class AllocationTests(unittest.TestCase):
    def test_worked_finite_excess_and_estimate(self):
        baseline = declaration()
        p = read(baseline).pools[0]
        self.assertEqual(
            (p.known_exposure_lower, p.known_exposure_upper, p.headroom_lower, p.headroom_upper),
            (7, 7, 1, 1),
        )
        self.assertEqual(p.state, S.COPPER_WITHIN_DECLARED_LIMIT)
        excess = read(
            replace(
                baseline,
                entries=baseline.entries
                + (entry("extra", 3, 3, kind=K.COPPER_OUTSTANDING_COMMITMENT),),
            )
        ).pools[0]
        self.assertEqual(
            (excess.state, excess.known_exposure_lower, excess.headroom_lower),
            (S.COPPER_LIMIT_EXCEEDED, 10, -2),
        )
        estimate = read(
            replace(
                baseline,
                entries=(
                    baseline.entries[0],
                    replace(baseline.entries[1], quantity=QuantityBand(5, 7, B.COPPER_ESTIMATED)),
                ),
            )
        ).pools[0]
        self.assertEqual(
            (
                estimate.state,
                estimate.known_exposure_lower,
                estimate.known_exposure_upper,
                estimate.headroom_lower,
                estimate.headroom_upper,
            ),
            (S.COPPER_LIMIT_UNCERTAIN, 7, 9, -1, 1),
        )

    def test_capacity_equality_and_zero(self):
        for lower, upper, expected in (
            (0, 0, S.COPPER_WITHIN_DECLARED_LIMIT),
            (0, 1, S.COPPER_LIMIT_UNCERTAIN),
            (1, 1, S.COPPER_LIMIT_EXCEEDED),
        ):
            with self.subTest(lower=lower, upper=upper):
                self.assertEqual(
                    read(declaration((entry(lower=lower, upper=upper),), (pool(capacity=0),)))
                    .pools[0]
                    .state,
                    expected,
                )
        self.assertEqual(
            read(declaration((entry(lower=8, upper=8),))).pools[0].state,
            S.COPPER_WITHIN_DECLARED_LIMIT,
        )
        self.assertEqual(
            read(declaration((entry(lower=8, upper=9),))).pools[0].state, S.COPPER_LIMIT_UNCERTAIN
        )

    def test_unknown_exposure_and_proven_exceedance(self):
        result = read(declaration((entry(quantity=None),)))
        self.assertEqual(result.pools[0].state, S.COPPER_EXPOSURE_INCOMPLETE)
        self.assertIsNone(result.pools[0].headroom_lower)
        self.assertFalse(result.pools[0].complete)
        result = read(declaration((entry(lower=9, upper=9), entry("unknown", quantity=None))))
        self.assertEqual(result.pools[0].state, S.COPPER_LIMIT_EXCEEDED)
        self.assertFalse(result.pools[0].complete)
        self.assertEqual(result.pools[0].known_exposure_lower, 9)

    def test_proposals_are_independent(self):
        proposal = entry("proposal", quantity=None, kind=K.COPPER_PROPOSAL)
        result = read(declaration((entry(), proposal))).pools[0]
        self.assertEqual(result.state, S.COPPER_WITHIN_DECLARED_LIMIT)
        self.assertTrue(result.complete)
        self.assertFalse(result.proposals_complete)
        self.assertEqual(read(declaration((proposal,))).pools[0].state, S.COPPER_NO_ENTRIES)
        huge = replace(proposal, quantity=QuantityBand(100, 100, B.COPPER_MEASURED))
        self.assertEqual(read(declaration((entry(), huge))).pools[0].known_exposure_upper, 2)
        committed = replace(huge, kind=K.COPPER_OUTSTANDING_COMMITMENT)
        self.assertEqual(
            read(declaration((entry(), committed))).pools[0].state, S.COPPER_LIMIT_EXCEEDED
        )

    def test_empty_and_all_unknown_pool_never_succeed(self):
        self.assertEqual(read(declaration((), ())).state, R.COPPER_NO_ALLOCATION)
        self.assertEqual(read(declaration(())).pools[0].state, S.COPPER_NO_ENTRIES)
        result = read(declaration((entry(pool_id="absent"),)))
        self.assertEqual(result.state, R.COPPER_INPUT_REJECTED)
        self.assertEqual(result.pools[0].state, S.COPPER_EXPOSURE_INCOMPLETE)
        self.assertEqual(len(result.burdens), 1)
        self.assertEqual(read(declaration((entry(),), ())).state, R.COPPER_INPUT_REJECTED)

    def test_bad_dimensions_and_duplicate_ids_block_complete_arithmetic(self):
        variants = [
            declaration((entry(), entry("bad", unit="person-minute"))),
            declaration((entry(), entry("bad", period_end=date(2026, 12, 1)))),
            declaration((entry(), entry())),
            declaration(pools=(pool(), pool(capacity=100))),
        ]
        for value in variants:
            with self.subTest(value=value):
                result = read(value)
                self.assertEqual(result.state, R.COPPER_INPUT_REJECTED)
                self.assertTrue(
                    all(
                        not p.complete and p.state != S.COPPER_WITHIN_DECLARED_LIMIT
                        for p in result.pools
                    )
                )
                self.assertEqual(len(result.burdens), len(value.entries))

    def test_unroutable_cost_blocks_otherwise_favorable_pool(self):
        result = read(
            declaration((entry(), entry("lost", pool_id="unknown", lower=100, upper=100)))
        )
        self.assertEqual(result.pools[0].state, S.COPPER_EXPOSURE_INCOMPLETE)
        self.assertEqual(result.pools[0].known_exposure_upper, 2)

    def test_no_cross_pool_or_period_netting(self):
        money = pool(pool_id="money", resource="cash", unit="USD-cent", capacity=4000)
        next_period = pool(
            pool_id="next",
            period_start=date(2026, 12, 1),
            period_end=date(2026, 12, 31),
            capacity=100,
        )
        value = declaration(
            (
                entry(lower=10, upper=10),
                entry("money-use", 1500, 1500, pool_id="money", unit="USD-cent"),
            ),
            (pool(), money, next_period),
        )
        result = read(value)
        self.assertEqual(
            [(p.known_exposure_upper, p.state) for p in result.pools],
            [
                (10, S.COPPER_LIMIT_EXCEEDED),
                (1500, S.COPPER_WITHIN_DECLARED_LIMIT),
                (0, S.COPPER_NO_ENTRIES),
            ],
        )

    def test_contestation_withholding_and_references_do_not_erase_use(self):
        plain = entry(lower=9, upper=9)
        protected = replace(
            plain,
            contested=True,
            attribution=A.COPPER_ATTRIBUTION_WITHHELD,
            bearer_ref=None,
            commitment_ref="synthetic:canceled",
            authorization_ref=None,
        )
        result = read(declaration((protected,)))
        self.assertEqual(result.pools[0].state, S.COPPER_LIMIT_EXCEEDED)
        self.assertTrue(result.burdens[0].contested)
        self.assertEqual(result.burdens[0].attribution, A.COPPER_ATTRIBUTION_WITHHELD)
        distinct = read(declaration((entry("one"), entry("two"))))
        self.assertEqual(distinct.pools[0].known_exposure_upper, 4)

    def test_review_date_is_not_a_period_filter(self):
        result = read_allocation(declaration(), as_of=date(2030, 1, 1))
        self.assertEqual(result.pools[0].known_exposure_upper, 7)

    def test_typed_api_rejects_malformed_quantities_and_config(self):
        for bad in (True, 1.0, -1):
            with self.subTest(bad=bad), self.assertRaises(DeclarationError):
                read(declaration((entry(quantity=QuantityBand(bad, 2, B.COPPER_ESTIMATED)),)))
        for band in (QuantityBand(3, 2, B.COPPER_ESTIMATED), QuantityBand(1, 2, B.COPPER_MEASURED)):
            with self.assertRaises(DeclarationError):
                read(declaration((entry(quantity=band),)))
        with self.assertRaises(DeclarationError):
            read_allocation(declaration(), as_of="2026-11-08")
        with self.assertRaises(TypeError):
            read_allocation(declaration(), as_of=DAY, rules=())
