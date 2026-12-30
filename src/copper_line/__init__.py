"""Reading Declared Resource Use and Commitments with Copper Line, version 2026.12.29."""

__version__ = "2026.12.29"

from .model import (
    AllocationDeclaration,
    BurdenFinding,
    CapacityFinding,
    CopperAttribution,
    CopperBasis,
    CopperCapacityState,
    CopperEntryKind,
    CopperIntakeCode,
    CopperReadState,
    CopperReport,
    IntakeFinding,
    QuantityBand,
    ResourceEntry,
    ResourcePool,
)
from .registry import COPPER_RULES, CopperRule, registry_digest
from .codec import (
    DeclarationError,
    canonical_json,
    content_digest,
    declaration_from_data,
    declaration_to_data,
    load_declaration,
    strict_json_loads,
)
from .evaluator import read_allocation
from .report import report_digest, report_to_data
from .archive import archive_report, load_archive, replay_archive
from .envelope import report_envelope

__all__ = [
    "AllocationDeclaration",
    "BurdenFinding",
    "CapacityFinding",
    "CopperAttribution",
    "CopperBasis",
    "CopperCapacityState",
    "CopperEntryKind",
    "CopperIntakeCode",
    "CopperReadState",
    "CopperReport",
    "IntakeFinding",
    "QuantityBand",
    "ResourceEntry",
    "ResourcePool",
    "COPPER_RULES",
    "CopperRule",
    "__version__",
    "registry_digest",
    "DeclarationError",
    "canonical_json",
    "content_digest",
    "declaration_from_data",
    "declaration_to_data",
    "load_declaration",
    "strict_json_loads",
    "read_allocation",
    "report_digest",
    "report_to_data",
    "archive_report",
    "load_archive",
    "replay_archive",
    "report_envelope",
    "LINE_SET_BINDING",
]

LINE_SET_BINDING = {
    "schema": "line-set-binding/1",
    "vocabulary_enums": (
        "CopperEntryKind",
        "CopperBasis",
        "CopperAttribution",
        "CopperReadState",
        "CopperCapacityState",
        "CopperIntakeCode",
    ),
    "registry": "COPPER_RULES",
    "digest": "registry_digest",
}
