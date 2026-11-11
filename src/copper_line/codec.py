"""Explicit strict JSON boundary; no coercion, reflection, or reference fetching."""

from __future__ import annotations

from datetime import date
import hashlib
import json
from .model import (
    AllocationDeclaration,
    CopperAttribution,
    CopperBasis,
    CopperEntryKind,
    QuantityBand,
    ResourceEntry,
    ResourcePool,
)

DECLARATION_SCHEMA = "copper.allocation/1.0"
REPORT_SCHEMA = "copper.report/1.0"


class DeclarationError(ValueError):
    """The supplied declaration cannot be represented by the native schema."""


def _unicode(value: str) -> str:
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeError as error:
        raise DeclarationError("unpaired Unicode surrogate is not supported") from error
    return value


def primitive(value: object) -> None:
    """Validate the deliberately small lossless canonical JSON domain."""
    if value is None or type(value) in (bool, int):
        return
    if type(value) is str:
        _unicode(value)
        return
    if type(value) is list:
        for item in value:
            primitive(item)
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise DeclarationError("JSON keys must be strings")
            _unicode(key)
            primitive(item)
        return
    raise DeclarationError("unsupported JSON value (floats are not native quantities)")


def _decimal_integer(value: int) -> str:
    """Spell an integer without the interpreter's decimal conversion ceiling."""
    if value == 0:
        return "0"
    negative = value < 0
    if negative:
        value = -value
    chunks: list[int] = []
    while value:
        value, chunk = divmod(value, 1_000_000_000)
        chunks.append(chunk)
    return (
        ("-" if negative else "")
        + str(chunks[-1])
        + "".join(f"{chunk:09d}" for chunk in reversed(chunks[:-1]))
    )


def _parse_decimal_integer(token: str) -> int:
    # json.loads has already enforced JSON's integer grammar.
    negative = token.startswith("-")
    digits = token[1:] if negative else token
    value = 0
    for start in range(0, len(digits), 9):
        chunk = digits[start : start + 9]
        value = value * 10 ** len(chunk) + int(chunk)
    return -value if negative else value


def _encode_primitive(value: object) -> str:
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is int:
        return _decimal_integer(value)
    if type(value) is str:
        return json.dumps(value, ensure_ascii=False)
    if type(value) is list:
        return "[" + ",".join(_encode_primitive(item) for item in value) + "]"
    if type(value) is dict:
        return (
            "{"
            + ",".join(
                json.dumps(key, ensure_ascii=False) + ":" + _encode_primitive(value[key])
                for key in sorted(value)
            )
            + "}"
        )
    raise DeclarationError("unsupported JSON value")


def canonical_json(value: object) -> str:
    primitive(value)
    return _encode_primitive(value)


def content_digest(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def strict_json_loads(text: str | bytes) -> object:
    def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in items:
            if key in result:
                raise DeclarationError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    def forbidden(value: str) -> object:
        raise DeclarationError(f"unsupported JSON number: {value}")

    try:
        if type(text) is bytes:
            text = text.decode("utf-8", errors="strict")
        if type(text) is not str:
            raise DeclarationError("JSON input must be text or UTF-8 bytes")
        value = json.loads(
            text,
            object_pairs_hook=pairs,
            parse_constant=forbidden,
            parse_float=forbidden,
            parse_int=_parse_decimal_integer,
        )
        primitive(value)
        return value
    except DeclarationError:
        raise
    except (UnicodeError, ValueError, RecursionError) as error:
        raise DeclarationError(f"invalid strict JSON: {error}") from error


def object_fields(value: object, fields: set[str], location: str) -> dict:
    if type(value) is not dict or set(value) != fields:
        raise DeclarationError(f"{location}: expected exactly {sorted(fields)}")
    return value


def text(value: object, location: str) -> str:
    if type(value) is not str or not value.strip():
        raise DeclarationError(f"{location}: expected nonempty text")
    return _unicode(value)


def optional_text(value: object, location: str) -> str | None:
    return None if value is None else text(value, location)


def integer(value: object, location: str) -> int:
    if type(value) is not int or value < 0:
        raise DeclarationError(f"{location}: expected nonnegative integer, not bool/float")
    return value


def exact_date(value: object, location: str) -> date:
    if type(value) is not str:
        raise DeclarationError(f"{location}: expected YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise DeclarationError(f"{location}: invalid date") from error
    if parsed.isoformat() != value:
        raise DeclarationError(f"{location}: expected exact YYYY-MM-DD")
    return parsed


def _period(row: dict, location: str) -> tuple[date, date]:
    start = exact_date(row["period_start"], location + ".period_start")
    end = exact_date(row["period_end"], location + ".period_end")
    if start > end:
        raise DeclarationError(f"{location}: reversed accounting period")
    return start, end


def _enum(cls, value: object, location: str):
    if type(value) is not str:
        raise DeclarationError(f"{location}: expected enum spelling")
    try:
        return cls(value)
    except ValueError as error:
        raise DeclarationError(f"{location}: unknown {cls.__name__}") from error


def declaration_from_data(value: object) -> AllocationDeclaration:
    primitive(value)
    root = object_fields(value, {"schema_version", "subject_id", "pools", "entries"}, "declaration")
    if root["schema_version"] != DECLARATION_SCHEMA:
        raise DeclarationError("unsupported declaration schema")
    subject = text(root["subject_id"], "subject_id")
    if type(root["pools"]) is not list or type(root["entries"]) is not list:
        raise DeclarationError("pools and entries must be arrays")
    pools = []
    for index, value in enumerate(root["pools"]):
        loc = f"pools[{index}]"
        row = object_fields(
            value,
            {"pool_id", "resource", "unit", "period_start", "period_end", "capacity", "source_ref"},
            loc,
        )
        start, end = _period(row, loc)
        pools.append(
            ResourcePool(
                text(row["pool_id"], loc),
                text(row["resource"], loc),
                text(row["unit"], loc),
                start,
                end,
                integer(row["capacity"], loc),
                text(row["source_ref"], loc),
            )
        )
    entries = []
    for index, value in enumerate(root["entries"]):
        loc = f"entries[{index}]"
        row = object_fields(
            value,
            {
                "entry_id",
                "pool_id",
                "unit",
                "period_start",
                "period_end",
                "kind",
                "quantity",
                "bearer_ref",
                "attribution",
                "contested",
                "source_ref",
                "commitment_ref",
                "authorization_ref",
            },
            loc,
        )
        start, end = _period(row, loc)
        quantity = None
        if row["quantity"] is not None:
            band = object_fields(row["quantity"], {"lower", "upper", "basis"}, loc + ".quantity")
            lower, upper = integer(band["lower"], loc), integer(band["upper"], loc)
            basis = _enum(CopperBasis, band["basis"], loc)
            if lower > upper or (basis is CopperBasis.COPPER_MEASURED and lower != upper):
                raise DeclarationError(f"{loc}: reversed band or nonexact measured quantity")
            quantity = QuantityBand(lower, upper, basis)
        attribution = _enum(CopperAttribution, row["attribution"], loc)
        bearer = optional_text(row["bearer_ref"], loc)
        if (attribution is CopperAttribution.COPPER_ATTRIBUTED) != (bearer is not None):
            raise DeclarationError(
                f"{loc}: attributed needs bearer; unattributed/withheld needs null bearer"
            )
        if type(row["contested"]) is not bool:
            raise DeclarationError(f"{loc}: contested must be bool")
        entries.append(
            ResourceEntry(
                text(row["entry_id"], loc),
                text(row["pool_id"], loc),
                text(row["unit"], loc),
                start,
                end,
                _enum(CopperEntryKind, row["kind"], loc),
                quantity,
                bearer,
                attribution,
                row["contested"],
                text(row["source_ref"], loc),
                optional_text(row["commitment_ref"], loc),
                optional_text(row["authorization_ref"], loc),
            )
        )
    return AllocationDeclaration(subject, tuple(pools), tuple(entries))


def load_declaration(text: str | bytes) -> AllocationDeclaration:
    return declaration_from_data(strict_json_loads(text))


def band_to_data(band: QuantityBand | None) -> dict | None:
    if band is None:
        return None
    if type(band) is not QuantityBand or type(band.basis) is not CopperBasis:
        raise DeclarationError("quantity requires QuantityBand and CopperBasis")
    return {"lower": band.lower, "upper": band.upper, "basis": band.basis.value}


def declaration_to_data(declaration: AllocationDeclaration) -> dict:
    if (
        type(declaration) is not AllocationDeclaration
        or type(declaration.pools) is not tuple
        or type(declaration.entries) is not tuple
    ):
        raise DeclarationError("expected frozen AllocationDeclaration with tuple records")
    pools, entries = [], []
    for pool in declaration.pools:
        if (
            type(pool) is not ResourcePool
            or type(pool.period_start) is not date
            or type(pool.period_end) is not date
        ):
            raise DeclarationError("expected ResourcePool with exact dates")
        pools.append(
            {
                "pool_id": pool.pool_id,
                "resource": pool.resource,
                "unit": pool.unit,
                "period_start": pool.period_start.isoformat(),
                "period_end": pool.period_end.isoformat(),
                "capacity": pool.capacity,
                "source_ref": pool.source_ref,
            }
        )
    for entry in declaration.entries:
        if (
            type(entry) is not ResourceEntry
            or type(entry.kind) is not CopperEntryKind
            or type(entry.attribution) is not CopperAttribution
            or type(entry.period_start) is not date
            or type(entry.period_end) is not date
        ):
            raise DeclarationError("expected ResourceEntry with native enums and exact dates")
        entries.append(
            {
                "entry_id": entry.entry_id,
                "pool_id": entry.pool_id,
                "unit": entry.unit,
                "period_start": entry.period_start.isoformat(),
                "period_end": entry.period_end.isoformat(),
                "kind": entry.kind.value,
                "quantity": band_to_data(entry.quantity),
                "bearer_ref": entry.bearer_ref,
                "attribution": entry.attribution.value,
                "contested": entry.contested,
                "source_ref": entry.source_ref,
                "commitment_ref": entry.commitment_ref,
                "authorization_ref": entry.authorization_ref,
            }
        )
    return {
        "schema_version": DECLARATION_SCHEMA,
        "subject_id": declaration.subject_id,
        "pools": pools,
        "entries": entries,
    }
