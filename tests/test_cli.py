import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from copper_line import canonical_json, declaration_to_data
from copper_line.cli import main
from test_allocation import declaration, entry


def test_cli_report_archive_replay_envelope_and_rejection(tmp_path, capsysbinary):
    source = tmp_path / "input.json"
    source.write_text(canonical_json(declaration_to_data(declaration())), encoding="utf-8")
    assert main(["report", str(source), "--as-of", "2026-11-08"]) == 0
    captured = capsysbinary.readouterr()
    report_bytes = captured.out
    assert captured.err == b""
    report = json.loads(report_bytes)
    assert report["pools"][0]["known_exposure_upper"] == 7
    archive = tmp_path / "archive.json"
    assert main(["archive", str(source), "--as-of", "2026-11-08", "--output", str(archive)]) == 0
    assert capsysbinary.readouterr().out == b""
    assert main(["replay", str(archive)]) == 0
    assert capsysbinary.readouterr().out == report_bytes
    assert (
        main(["envelope", str(source), "--as-of", "2026-11-08", "--source-ref", "synthetic:test"])
        == 0
    )
    envelope = json.loads(capsysbinary.readouterr().out)
    assert envelope["source_snapshot_refs"] == ["synthetic:test"]
    assert envelope["report_ref"] == hashlib.sha256(canonical_json(report).encode()).hexdigest()
    assert len(envelope) == 10
    rejected = declaration((entry(pool_id="unknown"),))
    source.write_text(canonical_json(declaration_to_data(rejected)), encoding="utf-8")
    assert main(["report", str(source), "--as-of", "2026-11-08"]) == 1
    assert json.loads(capsysbinary.readouterr().out)["read_state"] == "COPPER_INPUT_REJECTED"


def test_cli_replay_preserves_input_when_output_aliases_it(tmp_path, capsysbinary):
    source = tmp_path / "input.json"
    source.write_text(canonical_json(declaration_to_data(declaration())), encoding="utf-8")
    archive = tmp_path / "archive.json"
    assert main(["archive", str(source), "--as-of", "2026-11-08", "--output", str(archive)]) == 0
    original = archive.read_bytes()
    alias = tmp_path / "alias.json"
    alias.hardlink_to(archive)

    for output in (archive, alias):
        assert main(["replay", str(archive), "--output", str(output)]) == 2
        captured = capsysbinary.readouterr()
        assert captured.out == b""
        assert json.loads(captured.err)["detail"] == (
            "--output must identify a different file from the input"
        )
        assert archive.read_bytes() == original
        assert alias.read_bytes() == original

    assert main(["replay", str(archive)]) == 0
    assert capsysbinary.readouterr().out


def test_cli_errors_never_emit_numeric_success(tmp_path, capsysbinary):
    source = tmp_path / "input.json"
    for payload, review in ((b"\xff", "2026-11-08"), (b"{}", "2026-11-08")):
        source.write_bytes(payload)
        assert main(["report", str(source), "--as-of", review]) == 2
        captured = capsysbinary.readouterr()
        assert captured.out == b""
        assert json.loads(captured.err)["error"] == "COPPER_DECLARATION_ERROR"
    source.write_text(canonical_json(declaration_to_data(declaration())), encoding="utf-8")
    for arguments in (
        ["report", str(source), "--as-of", "not-a-date"],
        [
            "report",
            str(source),
            "--as-of",
            "2026-11-08",
            "--output",
            str(tmp_path / "missing" / "report.json"),
        ],
        ["replay", str(source)],
        ["report", str(Path(tmp_path / "absent.json")), "--as-of", "2026-11-08"],
    ):
        assert main(arguments) == 2
        captured = capsysbinary.readouterr()
        assert captured.out == b""
        assert json.loads(captured.err)["error"] == "COPPER_DECLARATION_ERROR"


def test_archive_preserves_existing_output_on_short_write(tmp_path):
    pytest.importorskip("resource")
    source = tmp_path / "input.json"
    source.write_text(canonical_json(declaration_to_data(declaration())), encoding="utf-8")
    output = tmp_path / "archive.json"
    args = ["archive", str(source), "--as-of", "2026-11-08", "--output", str(output)]
    assert main(args) == 0
    original = output.read_bytes()
    assert len(original) > 512
    completed = subprocess.run(
        [
            sys.executable,
            "-c",
            "import resource, signal, sys; "
            "signal.signal(signal.SIGXFSZ, signal.SIG_IGN); "
            "resource.setrlimit(resource.RLIMIT_FSIZE, (512, 512)); "
            "from copper_line.cli import main; sys.exit(main(sys.argv[1:]))",
            *args,
        ],
        capture_output=True,
        check=False,
    )
    assert completed.returncode == 2, completed.stderr
    assert output.read_bytes() == original
    assert set(tmp_path.iterdir()) == {source, output}
