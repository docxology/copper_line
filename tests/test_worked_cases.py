"""Run the manuscript's hand-derived controls from the public C1 input."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from copper_line import (
    CopperAttribution,
    CopperBasis,
    CopperCapacityState,
    CopperEntryKind,
    CopperIntakeCode,
    CopperReadState,
    QuantityBand,
    load_declaration,
    read_allocation,
    report_digest,
)


DAY = date(2026, 11, 8)
INPUT = Path(__file__).resolve().parents[1] / "examples" / "finite-time.json"


@pytest.fixture
def finite_time():
    return load_declaration(INPUT.read_bytes())


def measured(value):
    return QuantityBand(value, value, CopperBasis.COPPER_MEASURED)


def endpoints(pool):
    return (
        (pool.known_exposure_lower, pool.known_exposure_upper),
        (pool.headroom_lower, pool.headroom_upper),
    )


def test_c1_original_snapshot(finite_time):
    (pool,) = read_allocation(finite_time, as_of=DAY).pools
    assert pool.state is CopperCapacityState.COPPER_WITHIN_DECLARED_LIMIT
    assert pool.complete
    assert endpoints(pool) == ((7, 7), (1, 1))


def test_c2_add_commitment(finite_time):
    _, commitment = finite_time.entries
    added = replace(commitment, entry_id="additional", quantity=measured(3))
    submitted = replace(finite_time, entries=(*finite_time.entries, added))
    (pool,) = read_allocation(submitted, as_of=DAY).pools
    assert pool.state is CopperCapacityState.COPPER_LIMIT_EXCEEDED
    assert pool.complete
    assert endpoints(pool) == ((10, 10), (-2, -2))


def test_c3_widen_commitment(finite_time):
    use, commitment = finite_time.entries
    widened = replace(commitment, quantity=QuantityBand(5, 7, CopperBasis.COPPER_ESTIMATED))
    (pool,) = read_allocation(replace(finite_time, entries=(use, widened)), as_of=DAY).pools
    assert pool.state is CopperCapacityState.COPPER_LIMIT_UNCERTAIN
    assert pool.complete
    assert endpoints(pool) == ((7, 9), (-1, 1))


def test_c4_separate_unit_and_period(finite_time):
    (november,) = finite_time.pools
    use, commitment = finite_time.entries
    december_start, december_end = date(2026, 12, 1), date(2026, 12, 31)
    december = replace(
        november,
        pool_id="maintainer-december",
        period_start=december_start,
        period_end=december_end,
    )
    cash = replace(november, pool_id="cash", resource="cash", unit="USD-cent", capacity=4000)
    cash_use = replace(
        use, entry_id="cash-use", pool_id="cash", unit="USD-cent", quantity=measured(500)
    )
    cash_commitment = replace(
        commitment,
        entry_id="cash-remaining",
        pool_id="cash",
        unit="USD-cent",
        quantity=measured(1000),
    )
    december_use = replace(
        use,
        entry_id="december-use",
        pool_id=december.pool_id,
        period_start=december_start,
        period_end=december_end,
        quantity=measured(1),
    )
    submitted = replace(
        finite_time,
        pools=(november, cash, december),
        entries=(*finite_time.entries, cash_use, cash_commitment, december_use),
    )
    pools = read_allocation(submitted, as_of=DAY).pools
    assert [pool.pool_id for pool in pools] == [november.pool_id, cash.pool_id, december.pool_id]
    assert all(pool.state is CopperCapacityState.COPPER_WITHIN_DECLARED_LIMIT for pool in pools)
    assert [endpoints(pool) for pool in pools] == [
        ((7, 7), (1, 1)),
        ((1500, 1500), (2500, 2500)),
        ((1, 1), (7, 7)),
    ]


@pytest.mark.parametrize("protected,contested", [(True, False), (False, True), (True, True)])
def test_c5_attribution_changes_report_identity_without_changing_arithmetic(
    finite_time, protected, contested
):
    use, commitment = finite_time.entries
    changed = replace(
        commitment,
        attribution=CopperAttribution.COPPER_ATTRIBUTION_WITHHELD
        if protected
        else commitment.attribution,
        bearer_ref=None if protected else commitment.bearer_ref,
        contested=contested,
    )
    prior = read_allocation(finite_time, as_of=DAY)
    result = read_allocation(replace(finite_time, entries=(use, changed)), as_of=DAY)
    assert result.pools == prior.pools
    assert endpoints(result.pools[0]) == ((7, 7), (1, 1))
    assert result.burdens[1].attribution is changed.attribution
    assert result.burdens[1].bearer_ref == changed.bearer_ref
    assert result.burdens[1].contested is contested
    assert report_digest(result) != report_digest(prior)


def test_c6_simultaneous_unit_and_period_mismatches_remain_visible(finite_time):
    use, commitment = finite_time.entries
    wrong_unit = replace(commitment, entry_id="wrong-unit", unit="person-minute")
    wrong_period = replace(commitment, entry_id="wrong-period", period_end=date(2026, 12, 1))
    result = read_allocation(
        replace(finite_time, entries=(use, commitment, wrong_unit, wrong_period)), as_of=DAY
    )
    (pool,) = result.pools
    assert result.state is CopperReadState.COPPER_INPUT_REJECTED
    assert pool.state is CopperCapacityState.COPPER_EXPOSURE_INCOMPLETE
    assert not pool.complete
    assert endpoints(pool) == ((7, 7), (None, None))
    assert [finding.code for finding in result.intake] == [
        CopperIntakeCode.COPPER_DIMENSION_MISMATCH
    ] * 2
    assert [burden.entry_id for burden in result.burdens] == [
        use.entry_id,
        commitment.entry_id,
        wrong_unit.entry_id,
        wrong_period.entry_id,
    ]


@pytest.mark.parametrize(
    "known_use,state",
    [
        (2, CopperCapacityState.COPPER_EXPOSURE_INCOMPLETE),
        (9, CopperCapacityState.COPPER_LIMIT_EXCEEDED),
    ],
)
def test_c7_unknown_remaining_commitment(finite_time, known_use, state):
    use, commitment = finite_time.entries
    submitted = replace(
        finite_time,
        entries=(replace(use, quantity=measured(known_use)), replace(commitment, quantity=None)),
    )
    (pool,) = read_allocation(submitted, as_of=DAY).pools
    assert pool.state is state
    assert not pool.complete
    assert pool.proposals_complete
    assert pool.unquantified_entry_ids == (commitment.entry_id,)
    assert endpoints(pool) == ((known_use, known_use), (None, None))


def test_c7_unknown_proposal(finite_time):
    _, commitment = finite_time.entries
    unknown = replace(
        commitment, entry_id="possibly-needed", kind=CopperEntryKind.COPPER_PROPOSAL, quantity=None
    )
    result = read_allocation(
        replace(finite_time, entries=(*finite_time.entries, unknown)), as_of=DAY
    )
    (pool,) = result.pools
    assert pool.state is CopperCapacityState.COPPER_WITHIN_DECLARED_LIMIT
    assert pool.complete
    assert not pool.proposals_complete
    assert pool.proposal_entry_ids == (unknown.entry_id,)
    assert endpoints(pool) == ((7, 7), (1, 1))


@pytest.mark.parametrize(
    "lower,upper,state,headroom",
    [
        (0, 0, CopperCapacityState.COPPER_WITHIN_DECLARED_LIMIT, (0, 0)),
        (0, 1, CopperCapacityState.COPPER_LIMIT_UNCERTAIN, (-1, 0)),
        (1, 1, CopperCapacityState.COPPER_LIMIT_EXCEEDED, (-1, -1)),
    ],
)
def test_zero_capacity_boundaries(finite_time, lower, upper, state, headroom):
    (pool,) = finite_time.pools
    use, _ = finite_time.entries
    submitted = replace(
        finite_time,
        pools=(replace(pool, capacity=0),),
        entries=(replace(use, quantity=QuantityBand(lower, upper, CopperBasis.COPPER_ESTIMATED)),),
    )
    (finding,) = read_allocation(submitted, as_of=DAY).pools
    assert finding.state is state
    assert endpoints(finding) == ((lower, upper), headroom)


def test_zero_capacity_without_exposure_is_distinct_from_no_allocation(finite_time):
    (pool,) = finite_time.pools
    empty = replace(finite_time, pools=(replace(pool, capacity=0),), entries=())
    result = read_allocation(empty, as_of=DAY)
    (finding,) = result.pools
    assert result.state is CopperReadState.COPPER_READ
    assert finding.state is CopperCapacityState.COPPER_NO_ENTRIES
    assert endpoints(finding) == ((0, 0), (None, None))
    no_allocation = read_allocation(replace(empty, pools=()), as_of=DAY)
    assert no_allocation.state is CopperReadState.COPPER_NO_ALLOCATION
    assert not no_allocation.pools
