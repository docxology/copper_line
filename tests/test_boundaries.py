import copy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from copper_line import (
    AllocationDeclaration,
    DeclarationError,
    archive_report,
    canonical_json,
    content_digest,
    declaration_from_data,
    declaration_to_data,
    load_archive,
    load_declaration,
    replay_archive,
    report_digest,
    report_envelope,
    report_to_data,
    strict_json_loads,
)
from test_allocation import DAY, declaration, entry, read


def rehash(archive):
    archive["declaration_digest"] = content_digest(archive["declaration"])
    archive["report_digest"] = content_digest(archive["report"])
    archive["archive_digest"] = content_digest(
        {k: v for k, v in archive.items() if k != "archive_digest"}
    )
    return canonical_json(archive)


class BoundaryTests(unittest.TestCase):
    def test_strict_numbers_fields_shapes_and_unicode(self):
        for payload in (
            '{"a":1,"a":2}',
            '{"a":NaN}',
            '{"a":Infinity}',
            '{"a":1.0}',
            '{"a":1e0}',
            '{"a":"\\ud800"}',
        ):
            with self.subTest(payload=payload), self.assertRaises(DeclarationError):
                strict_json_loads(payload)
        for bad in (b"\xff", "{", "[]", "null"):
            with self.subTest(bad=bad), self.assertRaises(DeclarationError):
                load_declaration(bad)
        data = declaration_to_data(declaration())
        for key, value in (("capacity", True), ("capacity", -1), ("capacity", "8")):
            bad = copy.deepcopy(data)
            bad["pools"][0][key] = value
            with self.assertRaises(DeclarationError):
                declaration_from_data(bad)
        for mutation in (
            lambda d: d.update(extra="unknown"),
            lambda d: d["entries"][0].update(kind="canceled"),
            lambda d: d["entries"][0].update(contested=0),
            lambda d: d["entries"][0].update(period_start="20261101"),
            lambda d: d["entries"][0].update(bearer_ref=None),
        ):
            bad = copy.deepcopy(data)
            mutation(bad)
            with self.assertRaises(DeclarationError):
                declaration_from_data(bad)
        native = read(replace(declaration(), subject_id="synthetic:café-資源"))
        payload = canonical_json(archive_report(native))
        self.assertEqual(
            report_digest(replay_archive(payload.encode("utf-8"))), report_digest(native)
        )
        with self.assertRaises(DeclarationError):
            read(replace(declaration(), subject_id="bad\ud800"))

    def test_complete_archive_round_trip_including_blocking_intake(self):
        for value in (
            declaration(),
            declaration((entry(), entry("unknown", quantity=None))),
            declaration((entry(), entry())),
            AllocationDeclaration("synthetic:empty", (), ()),
        ):
            with self.subTest(value=value):
                original = read(value)
                archive = archive_report(original)
                replayed = replay_archive(canonical_json(archive))
                self.assertEqual(report_to_data(replayed), report_to_data(original))
                self.assertEqual(
                    load_archive(canonical_json(archive))["report_digest"], report_digest(original)
                )

    def test_archive_detects_direct_and_rehashed_report_tampering(self):
        original = archive_report(read(declaration()))
        corrupt = copy.deepcopy(original)
        corrupt["report"]["pools"][0]["known_exposure_upper"] = 0
        with self.assertRaises(DeclarationError):
            load_archive(canonical_json(corrupt))
        for change in (
            lambda a: a["report"]["burdens"][0].update(contested=True),
            lambda a: a["report"]["pools"][0].update(known_exposure_lower=0),
            lambda a: a["report"].update(scope_and_nonclaims=["false claim"]),
            lambda a: a.update(review_date="2026-11-09"),
        ):
            archive = copy.deepcopy(original)
            change(archive)
            with self.subTest(change=change), self.assertRaises(DeclarationError):
                replay_archive(rehash(archive))
        rejected = archive_report(read(declaration((entry(), entry()))))
        rejected["report"]["intake"] = []
        with self.assertRaises(DeclarationError):
            replay_archive(rehash(rejected))

    def test_archive_shape_policy_and_declaration_tampering(self):
        original = archive_report(read(declaration()))
        for mutate in (
            lambda a: a["policy"].update(native_version="9.0.0"),
            lambda a: a["declaration"]["entries"][0]["quantity"].update(upper=1, lower=1),
            lambda a: a["report"]["pools"][0].update(extra="unknown"),
            lambda a: a["report"].update(complete="true"),
        ):
            archive = copy.deepcopy(original)
            mutate(archive)
            with self.assertRaises(DeclarationError):
                replay_archive(rehash(archive))

    def test_envelope_binds_complete_report_not_scalar(self):
        native = read(declaration())
        envelope = report_envelope(native)
        encoded = json.dumps(
            report_to_data(native),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
        self.assertEqual(envelope["report_ref"], hashlib.sha256(encoded).hexdigest())
        protected = read(declaration((replace(entry(), contested=True),)))
        plain = read(declaration((entry(),)))
        self.assertNotEqual(
            report_envelope(protected)["report_ref"], report_envelope(plain)["report_ref"]
        )
        empty = report_envelope(read(AllocationDeclaration("synthetic:empty", (), ())))
        rejected = report_envelope(read(declaration((entry(pool_id="unknown"),), ())))
        self.assertNotEqual(empty["native_status"], rejected["native_status"])
        with self.assertRaises(DeclarationError):
            report_envelope(replace(native, subject_id="foreign-instrument"))
        with self.assertRaises(DeclarationError):
            report_envelope(replace(native, pools=()))

    def test_cli_strict_utf8_report_archive_replay_and_error_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            source.write_text(canonical_json(declaration_to_data(declaration())), encoding="utf-8")

            def command(*args):
                return subprocess.run(
                    [sys.executable, "-m", "copper_line", *map(str, args)], capture_output=True
                )

            reading = command("report", source, "--as-of", DAY.isoformat())
            self.assertEqual(reading.returncode, 0, reading.stderr)
            self.assertEqual(
                strict_json_loads(reading.stdout)["pools"][0]["known_exposure_upper"], 7
            )
            archive_path = Path(directory) / "archive.json"
            archived = command(
                "archive", source, "--as-of", DAY.isoformat(), "--output", archive_path
            )
            self.assertEqual(archived.returncode, 0, archived.stderr)
            replayed = command("replay", archive_path)
            self.assertEqual(replayed.returncode, 0, replayed.stderr)
            self.assertEqual(strict_json_loads(replayed.stdout), strict_json_loads(reading.stdout))
            missing_date = command("report", source)
            self.assertEqual(missing_date.returncode, 2)
            source.write_text(
                '{"schema_version":"copper.allocation/1.0","schema_version":null}', encoding="utf-8"
            )
            rejected = command("report", source, "--as-of", DAY.isoformat())
            self.assertEqual(rejected.returncode, 2)
            self.assertEqual(rejected.stdout, b"")
            source.write_text(
                canonical_json(declaration_to_data(declaration((entry(pool_id="missing"),)))),
                encoding="utf-8",
            )
            blocked = command("report", source, "--as-of", DAY.isoformat())
            self.assertEqual(blocked.returncode, 1)
            self.assertFalse(strict_json_loads(blocked.stdout)["complete"])

    def test_invalid_dimensions_and_envelope_references_are_not_coerced(self):
        original = declaration_to_data(declaration())
        for change in (
            lambda d: d.update(schema_version="copper.allocation/999"),
            lambda d: d.update(subject_id=" "),
            lambda d: d.update(entries={}),
            lambda d: d["pools"][0].update(period_start=None),
            lambda d: d["pools"][0].update(period_start="2026-12-01"),
            lambda d: d["entries"][0].update(kind=1),
        ):
            invalid = copy.deepcopy(original)
            change(invalid)
            with self.subTest(change=change), self.assertRaises(DeclarationError):
                declaration_from_data(invalid)
        native = read(declaration())
        for references in (["synthetic:source"], ("",), (None,)):
            with self.subTest(references=references), self.assertRaises(DeclarationError):
                report_envelope(native, source_snapshot_refs=references)

    def test_archive_rejects_malformed_native_vector_and_hashes(self):
        original = archive_report(read(declaration()))
        for change in (
            lambda a: a.update(schema_version="copper.archive/999"),
            lambda a: a["report"].update(line_id="iron_line"),
            lambda a: a["report"].update(read_state="foreign-state"),
            lambda a: a["report"].update(pools={}),
            lambda a: a["report"]["pools"][0].update(headroom_lower=True),
            lambda a: a.update(report_digest="A" * 64),
            lambda a: a.update(archive_digest="0" * 64),
            lambda a: a["policy"]["registry"][0].update(requirement="changed"),
        ):
            invalid = copy.deepcopy(original)
            change(invalid)
            with self.subTest(change=change), self.assertRaises(DeclarationError):
                load_archive(canonical_json(invalid))
