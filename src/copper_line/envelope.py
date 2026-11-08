"""Local ten-field common-envelope projection; no cross-line verdict."""

from .archive import checked_report
from .codec import DeclarationError, content_digest, text
from .model import CopperReport
from .registry import REGISTRY_VERSION


def report_envelope(report: CopperReport, *, source_snapshot_refs: tuple[str, ...] = ()) -> dict:
    """Export a coherent native report; references are caller assertions only.

    Empty refs permit explicit disclosure-reviewed synthetic exports. This function
    does not perform disclosure review or authorize publication of private content.
    """
    if type(source_snapshot_refs) is not tuple:
        raise DeclarationError("source_snapshot_refs must be a tuple of nonempty strings")
    for reference in source_snapshot_refs:
        text(reference, "source_snapshot_refs")
    native = checked_report(report)
    return {
        "schema_version": "line.report-envelope/1.0",
        "line_id": "copper_line",
        "subject_id": native["subject_id"],
        "review_date": native["as_of"],
        "registry_version": REGISTRY_VERSION,
        "registry_digest": native["registry_digest"],
        "native_status": {
            "read_state": native["read_state"],
            "complete": native["complete"],
            "pools": native["pools"],
            "intake": native["intake"],
            "burdens": native["burdens"],
        },
        "report_ref": content_digest(native),
        "source_snapshot_refs": list(source_snapshot_refs),
        "scope_and_nonclaims": native["scope_and_nonclaims"],
    }
