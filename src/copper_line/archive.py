"""Supported declaration archives; loading is structural, replay is computational."""

from .codec import (
    DECLARATION_SCHEMA,
    REPORT_SCHEMA,
    DeclarationError,
    canonical_json,
    content_digest,
    declaration_from_data,
    declaration_to_data,
    exact_date,
    integer,
    object_fields,
    strict_json_loads,
    text,
)
from .evaluator import read_allocation
from .model import CopperCapacityState, CopperIntakeCode, CopperReadState, CopperReport
from .registry import (
    COPPER_RULES,
    EVALUATOR_VERSION,
    REGISTRY_VERSION,
    __version__,
    registry_digest,
    registry_to_data,
)
from .report import report_to_data

ARCHIVE_SCHEMA = "copper.archive/1.0"


def effective_policy() -> dict:
    return {
        "line_id": "copper_line",
        "native_version": __version__,
        "declaration_schema": DECLARATION_SCHEMA,
        "report_schema": REPORT_SCHEMA,
        "evaluator_version": EVALUATOR_VERSION,
        "registry_version": REGISTRY_VERSION,
        "registry_digest": registry_digest(COPPER_RULES),
        "registry": registry_to_data(COPPER_RULES),
    }


def checked_report(report: CopperReport) -> dict:
    if type(report) is not CopperReport:
        raise DeclarationError("expected CopperReport")
    actual = report_to_data(report)
    expected = report_to_data(read_allocation(report.declaration, as_of=report.as_of))
    if canonical_json(actual) != canonical_json(expected):
        raise DeclarationError("report does not correspond to native declaration and policy")
    return actual


def archive_report(report: CopperReport) -> dict:
    reading = checked_report(report)
    declaration = declaration_to_data(report.declaration)
    body = {
        "schema_version": ARCHIVE_SCHEMA,
        "policy": effective_policy(),
        "review_date": report.as_of.isoformat(),
        "declaration": declaration,
        "declaration_digest": content_digest(declaration),
        "report": reading,
        "report_digest": content_digest(reading),
    }
    return {**body, "archive_digest": content_digest(body)}


def _bool(value: object) -> None:
    if type(value) is not bool:
        raise DeclarationError("expected JSON boolean")


def _array(value: object) -> list:
    if type(value) is not list:
        raise DeclarationError("expected JSON array")
    return value


def _strings(value: object) -> None:
    for item in _array(value):
        text(item, "array item")


def _choice(cls, value: object) -> None:
    if type(value) is not str or value not in {e.value for e in cls}:
        raise DeclarationError(f"invalid {cls.__name__}")


def _digest(value: object) -> None:
    if (
        type(value) is not str
        or len(value) != 64
        or any(c not in "0123456789abcdef" for c in value)
    ):
        raise DeclarationError("expected lowercase SHA-256 digest")


def _report_shape(value: object) -> None:
    row = object_fields(
        value,
        {
            "schema_version",
            "line_id",
            "native_version",
            "evaluator_version",
            "registry_version",
            "registry_digest",
            "subject_id",
            "as_of",
            "read_state",
            "complete",
            "declaration",
            "intake",
            "pools",
            "burdens",
            "scope_and_nonclaims",
        },
        "report",
    )
    if row["schema_version"] != REPORT_SCHEMA or row["line_id"] != "copper_line":
        raise DeclarationError("unsupported native report identity")
    for name in ("native_version", "evaluator_version", "registry_version", "subject_id"):
        text(row[name], name)
    _digest(row["registry_digest"])
    exact_date(row["as_of"], "as_of")
    _choice(CopperReadState, row["read_state"])
    _bool(row["complete"])
    declaration_from_data(row["declaration"])
    _strings(row["scope_and_nonclaims"])
    for item in _array(row["intake"]):
        f = object_fields(
            item, {"code", "location", "detail", "blocks_complete_arithmetic"}, "intake"
        )
        _choice(CopperIntakeCode, f["code"])
        text(f["location"], "location")
        text(f["detail"], "detail")
        _bool(f["blocks_complete_arithmetic"])
    for item in _array(row["pools"]):
        p = object_fields(
            item,
            {
                "pool_index",
                "pool_id",
                "capacity",
                "unit",
                "period_start",
                "period_end",
                "state",
                "complete",
                "exposure_entry_ids",
                "known_exposure_lower",
                "known_exposure_upper",
                "headroom_lower",
                "headroom_upper",
                "proposal_entry_ids",
                "known_proposal_lower",
                "known_proposal_upper",
                "proposals_complete",
                "unquantified_entry_ids",
            },
            "pool finding",
        )
        for key in (
            "pool_index",
            "capacity",
            "known_exposure_lower",
            "known_exposure_upper",
            "known_proposal_lower",
            "known_proposal_upper",
        ):
            integer(p[key], key)
        for key in ("headroom_lower", "headroom_upper"):
            if p[key] is not None and type(p[key]) is not int:
                raise DeclarationError("headroom must be signed integer or null")
        text(p["pool_id"], "pool_id")
        text(p["unit"], "unit")
        exact_date(p["period_start"], "period_start")
        exact_date(p["period_end"], "period_end")
        _choice(CopperCapacityState, p["state"])
        _bool(p["complete"])
        _bool(p["proposals_complete"])
        for key in ("exposure_entry_ids", "proposal_entry_ids", "unquantified_entry_ids"):
            _strings(p[key])
    # Burden rows carry the entry surface without dimensions, which are retained
    # losslessly in the declaration. Validate them using that native entry schema.
    for item in _array(row["burdens"]):
        b = object_fields(
            item,
            {
                "entry_index",
                "entry_id",
                "pool_id",
                "kind",
                "quantity",
                "attribution",
                "bearer_ref",
                "contested",
                "source_ref",
                "commitment_ref",
                "authorization_ref",
            },
            "burden finding",
        )
        integer(b["entry_index"], "entry_index")
        entry = {k: v for k, v in b.items() if k != "entry_index"}
        entry.update(
            {"unit": "shape-validation", "period_start": "2000-01-01", "period_end": "2000-01-01"}
        )
        declaration_from_data(
            {
                "schema_version": DECLARATION_SCHEMA,
                "subject_id": "shape-validation",
                "pools": [],
                "entries": [entry],
            }
        )


def _check_cross_field_consistency(archive: dict, policy: dict) -> None:
    report = archive["report"]
    declaration = archive["declaration"]
    if archive["review_date"] != report["as_of"]:
        raise DeclarationError("archive review date does not match report as_of")
    if canonical_json(declaration) != canonical_json(report["declaration"]):
        raise DeclarationError("archive declaration does not match report declaration")
    if policy["declaration_schema"] != declaration["schema_version"]:
        raise DeclarationError("archive policy declaration schema does not match declaration")
    if report["subject_id"] != declaration["subject_id"]:
        raise DeclarationError("report subject does not match declaration subject")
    for pool in report["pools"]:
        if pool["period_start"] > pool["period_end"]:
            raise DeclarationError("report pool period start is after period end")
    for key in (
        "line_id",
        "native_version",
        "evaluator_version",
        "registry_version",
        "registry_digest",
    ):
        if policy[key] != report[key]:
            raise DeclarationError(f"archive policy {key} does not match report")
    if policy["report_schema"] != report["schema_version"]:
        raise DeclarationError("archive policy report schema does not match report")


def load_archive(payload: str | bytes) -> dict:
    """Validate structure and content hashes, without asserting replay or truth."""
    archive = object_fields(
        strict_json_loads(payload),
        {
            "schema_version",
            "policy",
            "review_date",
            "declaration",
            "declaration_digest",
            "report",
            "report_digest",
            "archive_digest",
        },
        "archive",
    )
    if archive["schema_version"] != ARCHIVE_SCHEMA:
        raise DeclarationError("unsupported archive schema")
    policy = object_fields(archive["policy"], set(effective_policy()), "policy")
    for key in set(policy) - {"registry"}:
        text(policy[key], key)
    _digest(policy["registry_digest"])
    for item in _array(policy["registry"]):
        rule = object_fields(item, {"rule_id", "stage", "requirement"}, "rule")
        for key in rule:
            text(rule[key], key)
    if content_digest(policy["registry"]) != policy["registry_digest"]:
        raise DeclarationError("registry digest mismatch")
    exact_date(archive["review_date"], "review_date")
    declaration_from_data(archive["declaration"])
    _report_shape(archive["report"])
    _check_cross_field_consistency(archive, policy)
    for key in ("declaration_digest", "report_digest", "archive_digest"):
        _digest(archive[key])
    if (
        content_digest(archive["declaration"]) != archive["declaration_digest"]
        or content_digest(archive["report"]) != archive["report_digest"]
    ):
        raise DeclarationError("archive declaration/report digest mismatch")
    body = {k: v for k, v in archive.items() if k != "archive_digest"}
    if content_digest(body) != archive["archive_digest"]:
        raise DeclarationError("archive content digest mismatch")
    return archive


def replay_archive(payload: str | bytes) -> CopperReport:
    archive = load_archive(payload)
    if canonical_json(archive["policy"]) != canonical_json(effective_policy()):
        raise DeclarationError("incompatible producing native/schema/evaluator/registry policy")
    report = read_allocation(
        declaration_from_data(archive["declaration"]),
        as_of=exact_date(archive["review_date"], "review_date"),
    )
    if canonical_json(archive_report(report)) != canonical_json(archive):
        raise DeclarationError("complete replay correspondence failed")
    return report
