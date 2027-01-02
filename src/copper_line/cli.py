"""Strict JSON command-line boundary; all native work delegates to the core."""

import argparse
from pathlib import Path
import stat
import sys
import tempfile
from .archive import archive_report, replay_archive
from .codec import DeclarationError, canonical_json, exact_date, load_declaration
from .envelope import report_envelope
from .evaluator import read_allocation
from .model import CopperReadState
from .report import report_to_data


def _write_output(path: Path, content: bytes) -> None:
    """Replace an output file only after the complete result is written."""
    target = path.resolve()
    try:
        previous = target.stat()
    except FileNotFoundError:
        previous = None
    if previous is not None and not stat.S_ISREG(previous.st_mode):
        raise OSError("--output must identify a regular file")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
            temporary = Path(output.name)
            output.write(content)
        if previous is not None:
            temporary.chmod(previous.st_mode & 0o777)
        temporary.replace(target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="copper-line",
        description="Read declared finite-resource exposure; no permission or fairness verdict.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("report", "archive", "envelope"):
        sub = commands.add_parser(name)
        sub.add_argument("input", type=Path, help="strict UTF-8 allocation JSON")
        sub.add_argument(
            "--as-of", required=True, help="explicit YYYY-MM-DD review date, not period filter"
        )
        sub.add_argument("--output", type=Path)
        if name == "envelope":
            sub.add_argument(
                "--source-ref",
                action="append",
                default=[],
                help="caller-declared source snapshot reference; may be omitted for reviewed synthetic exports",
            )
    replay = commands.add_parser(
        "replay", help="recompute complete supported archive correspondence"
    )
    replay.add_argument("input", type=Path)
    replay.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        payload = args.input.read_bytes()
        if args.command == "replay":
            report = replay_archive(payload)
            result = report_to_data(report)
        else:
            report = read_allocation(
                load_declaration(payload), as_of=exact_date(args.as_of, "as_of")
            )
            if args.command == "report":
                result = report_to_data(report)
            elif args.command == "archive":
                result = archive_report(report)
            else:
                result = report_envelope(report, source_snapshot_refs=tuple(args.source_ref))
        encoded = (canonical_json(result) + "\n").encode("utf-8")
        if args.output is None:
            sys.stdout.buffer.write(encoded)
        else:
            try:
                if args.output.samefile(args.input):
                    raise ValueError("--output must identify a different file from the input")
            except FileNotFoundError:
                pass
            _write_output(args.output, encoded)
        return 1 if report.state is CopperReadState.COPPER_INPUT_REJECTED else 0
    except (DeclarationError, OSError, ValueError, RecursionError) as error:
        diagnostic = {
            "error": "COPPER_DECLARATION_ERROR",
            "detail": str(error).encode("utf-8", "backslashreplace").decode("utf-8"),
        }
        sys.stderr.buffer.write((canonical_json(diagnostic) + "\n").encode("utf-8"))
        return 2
