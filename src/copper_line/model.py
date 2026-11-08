"""Copper's dimensioned declaration and complete native reading records."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum


class CopperEntryKind(str, Enum):
    COPPER_RECORDED_USE = "COPPER_RECORDED_USE"
    COPPER_OUTSTANDING_COMMITMENT = "COPPER_OUTSTANDING_COMMITMENT"
    COPPER_PROPOSAL = "COPPER_PROPOSAL"


class CopperBasis(str, Enum):
    COPPER_MEASURED = "COPPER_MEASURED"
    COPPER_ESTIMATED = "COPPER_ESTIMATED"


class CopperAttribution(str, Enum):
    COPPER_ATTRIBUTED = "COPPER_ATTRIBUTED"
    COPPER_UNATTRIBUTED = "COPPER_UNATTRIBUTED"
    COPPER_ATTRIBUTION_WITHHELD = "COPPER_ATTRIBUTION_WITHHELD"


class CopperReadState(str, Enum):
    COPPER_READ = "COPPER_READ"
    COPPER_INPUT_REJECTED = "COPPER_INPUT_REJECTED"
    COPPER_NO_ALLOCATION = "COPPER_NO_ALLOCATION"


class CopperCapacityState(str, Enum):
    COPPER_WITHIN_DECLARED_LIMIT = "COPPER_WITHIN_DECLARED_LIMIT"
    COPPER_LIMIT_UNCERTAIN = "COPPER_LIMIT_UNCERTAIN"
    COPPER_LIMIT_EXCEEDED = "COPPER_LIMIT_EXCEEDED"
    COPPER_NO_ENTRIES = "COPPER_NO_ENTRIES"
    COPPER_EXPOSURE_INCOMPLETE = "COPPER_EXPOSURE_INCOMPLETE"


class CopperIntakeCode(str, Enum):
    COPPER_DUPLICATE_POOL = "COPPER_DUPLICATE_POOL"
    COPPER_DUPLICATE_ENTRY = "COPPER_DUPLICATE_ENTRY"
    COPPER_UNKNOWN_POOL = "COPPER_UNKNOWN_POOL"
    COPPER_DIMENSION_MISMATCH = "COPPER_DIMENSION_MISMATCH"
    COPPER_UNQUANTIFIED = "COPPER_UNQUANTIFIED"


@dataclass(frozen=True)
class QuantityBand:
    lower: int
    upper: int
    basis: CopperBasis


@dataclass(frozen=True)
class ResourcePool:
    pool_id: str
    resource: str
    unit: str
    period_start: date
    period_end: date
    capacity: int
    source_ref: str


@dataclass(frozen=True)
class ResourceEntry:
    entry_id: str
    pool_id: str
    unit: str
    period_start: date
    period_end: date
    kind: CopperEntryKind
    quantity: QuantityBand | None
    bearer_ref: str | None
    attribution: CopperAttribution
    contested: bool
    source_ref: str
    commitment_ref: str | None = None
    authorization_ref: str | None = None


@dataclass(frozen=True)
class AllocationDeclaration:
    subject_id: str
    pools: tuple[ResourcePool, ...]
    entries: tuple[ResourceEntry, ...]


@dataclass(frozen=True)
class IntakeFinding:
    code: CopperIntakeCode
    location: str
    detail: str
    blocks_complete_arithmetic: bool


@dataclass(frozen=True)
class CapacityFinding:
    pool_index: int
    pool_id: str
    capacity: int
    unit: str
    period_start: date
    period_end: date
    state: CopperCapacityState
    complete: bool
    exposure_entry_ids: tuple[str, ...]
    known_exposure_lower: int
    known_exposure_upper: int
    headroom_lower: int | None
    headroom_upper: int | None
    proposal_entry_ids: tuple[str, ...]
    known_proposal_lower: int
    known_proposal_upper: int
    proposals_complete: bool
    unquantified_entry_ids: tuple[str, ...]


@dataclass(frozen=True)
class BurdenFinding:
    entry_index: int
    entry_id: str
    pool_id: str
    kind: CopperEntryKind
    quantity: QuantityBand | None
    attribution: CopperAttribution
    bearer_ref: str | None
    contested: bool
    source_ref: str
    commitment_ref: str | None
    authorization_ref: str | None


@dataclass(frozen=True)
class CopperReport:
    subject_id: str
    as_of: date
    state: CopperReadState
    declaration: AllocationDeclaration
    intake: tuple[IntakeFinding, ...]
    pools: tuple[CapacityFinding, ...]
    burdens: tuple[BurdenFinding, ...]
