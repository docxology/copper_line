"""The descriptive, non-configurable native arithmetic contract."""

from dataclasses import dataclass
from . import __version__
from .codec import content_digest

__all__ = [
    "__version__",
    "CopperRule",
    "COPPER_RULES",
    "EVALUATOR_VERSION",
    "REGISTRY_VERSION",
    "NONCLAIMS",
    "registry_to_data",
    "registry_digest",
]

EVALUATOR_VERSION = "copper.dimensioned-exposure/1.0"
REGISTRY_VERSION = "copper.rules/1.0"


@dataclass(frozen=True)
class CopperRule:
    rule_id: str
    stage: str
    requirement: str


COPPER_RULES = (
    CopperRule(
        "copper.identity",
        "intake",
        "Duplicate pool/entry identities, unknown pools, and unit/period mismatches block complete arithmetic globally; retain every row.",
    ),
    CopperRule(
        "copper.quantities",
        "intake",
        "Only nonnegative integer bounds; measured bounds equal; null means unquantified, never zero.",
    ),
    CopperRule(
        "copper.exposure",
        "account",
        "Sum recorded use plus explicitly remaining commitments within each exact pool only; proposals separate; no conversion or netting.",
    ),
    CopperRule(
        "copper.capacity",
        "compare",
        "Known lower greater than capacity proves exceedance; otherwise incomplete prevents within; complete upper over capacity is uncertain; upper at capacity is within.",
    ),
    CopperRule(
        "copper.empty",
        "compare",
        "No exposure rows is no-entries, not within; no pools and no entries is no-allocation.",
    ),
    CopperRule(
        "copper.burden",
        "attribute",
        "Preserve bearer attribution, withholding, contestation, sources, commitment and authorization declarations; never infer consent or authority.",
    ),
    CopperRule(
        "copper.snapshot",
        "scope",
        "Review date dates a snapshot reading, not a period filter; caller must preserve use across revisions; no historical completeness claim.",
    ),
)


def registry_to_data(registry: tuple[CopperRule, ...]) -> list[dict]:
    if (
        type(registry) is not tuple
        or not registry
        or any(type(rule) is not CopperRule for rule in registry)
    ):
        raise ValueError("expected nonempty tuple of CopperRule")
    return [
        {"rule_id": r.rule_id, "stage": r.stage, "requirement": r.requirement} for r in registry
    ]


def registry_digest(registry: tuple[CopperRule, ...] = COPPER_RULES) -> str:
    """Content identity of the given descriptive registry, not configurable execution."""
    return content_digest(registry_to_data(registry))


NONCLAIMS = (
    "Declared quantities, bounds, capacities, references and attribution are not authenticated or verified exhaustive; references are never fetched.",
    "No fairness, efficiency, optimality, affordability, legal liability, authority, ownership, consent, accommodation, permission, or Red/Violet clearance is inferred.",
    "No cross-pool/unit/currency/period total, conversion, netting, scheduling, or forecast is produced; estimated bounds are not confidence intervals.",
    "Outstanding commitments are caller-declared remaining amounts excluding recorded use; snapshot arithmetic cannot verify conservation across caller-authored revisions.",
    "as_of dates this reading and does not filter, prorate, or convert the explicitly declared inclusive accounting periods.",
    "Content digests and replay establish calculation correspondence, not truth, authenticity, source availability, or publication approval.",
)
