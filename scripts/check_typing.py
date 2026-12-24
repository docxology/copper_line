"""Exercise public type information in an installed Copper distribution."""

from datetime import date
from pathlib import Path

from copper_line import load_declaration, read_allocation, report_to_data


def read_report(path: Path) -> dict:
    declaration = load_declaration(path.read_bytes())
    report = read_allocation(declaration, as_of=date(2026, 11, 8))
    return report_to_data(report)
