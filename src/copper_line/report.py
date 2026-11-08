"""Lossless, explicit native report projection and complete report identity."""

from .codec import REPORT_SCHEMA, band_to_data, content_digest, declaration_to_data
from .model import CopperReport
from .registry import (
    COPPER_RULES,
    EVALUATOR_VERSION,
    NONCLAIMS,
    REGISTRY_VERSION,
    __version__,
    registry_digest,
)


def report_to_data(report: CopperReport) -> dict:
    return {
        "schema_version": REPORT_SCHEMA,
        "line_id": "copper_line",
        "native_version": __version__,
        "evaluator_version": EVALUATOR_VERSION,
        "registry_version": REGISTRY_VERSION,
        "registry_digest": registry_digest(COPPER_RULES),
        "subject_id": report.subject_id,
        "as_of": report.as_of.isoformat(),
        "read_state": report.state.value,
        "complete": all(p.complete for p in report.pools)
        and not any(f.blocks_complete_arithmetic for f in report.intake),
        "declaration": declaration_to_data(report.declaration),
        "intake": [
            {
                "code": f.code.value,
                "location": f.location,
                "detail": f.detail,
                "blocks_complete_arithmetic": f.blocks_complete_arithmetic,
            }
            for f in report.intake
        ],
        "pools": [
            {
                "pool_index": p.pool_index,
                "pool_id": p.pool_id,
                "capacity": p.capacity,
                "unit": p.unit,
                "period_start": p.period_start.isoformat(),
                "period_end": p.period_end.isoformat(),
                "state": p.state.value,
                "complete": p.complete,
                "exposure_entry_ids": list(p.exposure_entry_ids),
                "known_exposure_lower": p.known_exposure_lower,
                "known_exposure_upper": p.known_exposure_upper,
                "headroom_lower": p.headroom_lower,
                "headroom_upper": p.headroom_upper,
                "proposal_entry_ids": list(p.proposal_entry_ids),
                "known_proposal_lower": p.known_proposal_lower,
                "known_proposal_upper": p.known_proposal_upper,
                "proposals_complete": p.proposals_complete,
                "unquantified_entry_ids": list(p.unquantified_entry_ids),
            }
            for p in report.pools
        ],
        "burdens": [
            {
                "entry_index": b.entry_index,
                "entry_id": b.entry_id,
                "pool_id": b.pool_id,
                "kind": b.kind.value,
                "quantity": band_to_data(b.quantity),
                "attribution": b.attribution.value,
                "bearer_ref": b.bearer_ref,
                "contested": b.contested,
                "source_ref": b.source_ref,
                "commitment_ref": b.commitment_ref,
                "authorization_ref": b.authorization_ref,
            }
            for b in report.burdens
        ],
        "scope_and_nonclaims": list(NONCLAIMS),
    }


def report_digest(report: CopperReport) -> str:
    return content_digest(report_to_data(report))
