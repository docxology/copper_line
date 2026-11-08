"""One staged evaluator: validate, identify, account, compare, attribute."""

from collections import Counter
from datetime import date
from .codec import DeclarationError, declaration_from_data, declaration_to_data
from .model import (
    AllocationDeclaration,
    BurdenFinding,
    CapacityFinding,
    CopperCapacityState,
    CopperEntryKind,
    CopperIntakeCode,
    CopperReadState,
    CopperReport,
    IntakeFinding,
)


def read_allocation(declaration: AllocationDeclaration, *, as_of: date) -> CopperReport:
    """Read one snapshot. Malformed schema/configuration raises DeclarationError.

    Well-shaped but semantically inconsistent rows remain in a rejected report.
    Such rows block complete arithmetic globally, never disappear optimistically.
    """
    if type(as_of) is not date:
        raise DeclarationError("as_of is mandatory and must be an exact datetime.date")
    # The typed API obeys the same validation as JSON; annotations do not enforce types.
    declaration = declaration_from_data(declaration_to_data(declaration))
    pools, entries = declaration.pools, declaration.entries
    pool_counts = Counter(p.pool_id for p in pools)
    entry_counts = Counter(e.entry_id for e in entries)
    unique_pools = {p.pool_id: p for p in pools if pool_counts[p.pool_id] == 1}
    intake = []
    usable = []
    for index, pool in enumerate(pools):
        if pool_counts[pool.pool_id] > 1:
            intake.append(
                IntakeFinding(
                    CopperIntakeCode.COPPER_DUPLICATE_POOL, f"pools[{index}]", pool.pool_id, True
                )
            )
    for index, entry in enumerate(entries):
        location = f"entries[{index}]"
        valid = True
        if entry_counts[entry.entry_id] > 1:
            intake.append(
                IntakeFinding(
                    CopperIntakeCode.COPPER_DUPLICATE_ENTRY, location, entry.entry_id, True
                )
            )
            valid = False
        entry_pool = unique_pools.get(entry.pool_id)
        if entry_pool is None:
            intake.append(
                IntakeFinding(
                    CopperIntakeCode.COPPER_UNKNOWN_POOL,
                    location,
                    "unknown or ambiguous pool: " + entry.pool_id,
                    True,
                )
            )
            valid = False
        elif (entry.unit, entry.period_start, entry.period_end) != (
            entry_pool.unit,
            entry_pool.period_start,
            entry_pool.period_end,
        ):
            intake.append(
                IntakeFinding(
                    CopperIntakeCode.COPPER_DIMENSION_MISMATCH,
                    location,
                    "unit and inclusive accounting period must match exactly",
                    True,
                )
            )
            valid = False
        if entry.quantity is None:
            intake.append(
                IntakeFinding(
                    CopperIntakeCode.COPPER_UNQUANTIFIED,
                    location,
                    "quantity retained as unknown",
                    False,
                )
            )
        usable.append(valid)
    blocked = any(f.blocks_complete_arithmetic for f in intake)
    findings = []
    for index, pool in enumerate(pools):
        attached = [e for e, valid in zip(entries, usable) if valid and e.pool_id == pool.pool_id]
        exposure = [e for e in attached if e.kind is not CopperEntryKind.COPPER_PROPOSAL]
        proposals = [e for e in attached if e.kind is CopperEntryKind.COPPER_PROPOSAL]
        lower = sum(e.quantity.lower for e in exposure if e.quantity is not None)
        upper = sum(e.quantity.upper for e in exposure if e.quantity is not None)
        unknown = tuple(e.entry_id for e in exposure if e.quantity is None)
        complete = not blocked and not unknown
        # Only unambiguous valid rows contribute known bounds. Additional unavailable
        # nonnegative exposure cannot invalidate a lower-bound proof of exceedance.
        if lower > pool.capacity:
            state = CopperCapacityState.COPPER_LIMIT_EXCEEDED
        elif not complete:
            state = CopperCapacityState.COPPER_EXPOSURE_INCOMPLETE
        elif not exposure:
            state = CopperCapacityState.COPPER_NO_ENTRIES
        elif upper > pool.capacity:
            state = CopperCapacityState.COPPER_LIMIT_UNCERTAIN
        else:
            state = CopperCapacityState.COPPER_WITHIN_DECLARED_LIMIT
        findings.append(
            CapacityFinding(
                index,
                pool.pool_id,
                pool.capacity,
                pool.unit,
                pool.period_start,
                pool.period_end,
                state,
                complete,
                tuple(e.entry_id for e in exposure),
                lower,
                upper,
                pool.capacity - upper if complete and exposure else None,
                pool.capacity - lower if complete and exposure else None,
                tuple(e.entry_id for e in proposals),
                sum(e.quantity.lower for e in proposals if e.quantity is not None),
                sum(e.quantity.upper for e in proposals if e.quantity is not None),
                not blocked and all(e.quantity is not None for e in proposals),
                unknown,
            )
        )
    burdens = tuple(
        BurdenFinding(
            i,
            e.entry_id,
            e.pool_id,
            e.kind,
            e.quantity,
            e.attribution,
            e.bearer_ref,
            e.contested,
            e.source_ref,
            e.commitment_ref,
            e.authorization_ref,
        )
        for i, e in enumerate(entries)
    )
    read_state = (
        CopperReadState.COPPER_INPUT_REJECTED
        if blocked
        else CopperReadState.COPPER_NO_ALLOCATION
        if not pools and not entries
        else CopperReadState.COPPER_READ
    )
    return CopperReport(
        declaration.subject_id,
        as_of,
        read_state,
        declaration,
        tuple(intake),
        tuple(findings),
        burdens,
    )
