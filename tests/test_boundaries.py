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
from test_allocation import DAY, declaration, entry, pool, read


def rehash(archive):
    archive["declaration_digest"] = content_digest(archive["declaration"])
    archive["report_digest"] = content_digest(archive["report"])
    archive["archive_digest"] = content_digest(
        {k: v for k, v in archive.items() if k != "archive_digest"}
    )
    return canonical_json(archive)


class BoundaryTests(unittest.TestCase):
    def test_decimal_codec_preserves_ordinary_canonical_bytes(self):
        for value in (
            None,
            True,
            False,
            0,
            -42,
            10**40,
            {"é": ['quote"\\\n\t', "資源𐀀", -123], "a": {"z": None, "b": True}},
            declaration_to_data(declaration()),
        ):
            with self.subTest(value=value):
                expected = json.dumps(
                    value,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                    allow_nan=False,
                )
                self.assertEqual(canonical_json(value), expected)
                self.assertEqual(strict_json_loads(expected), value)

    def test_decimal_codec_has_no_process_conversion_ceiling_or_string_markers(self):
        limit_before = getattr(sys, "get_int_max_str_digits", lambda: None)()
        digits = "1234567890" * 501
        value = strict_json_loads('{"n":-' + digits + ',"literal":"' + digits + '"}')
        self.assertIs(type(value["n"]), int)
        self.assertEqual(value["literal"], digits)
        self.assertEqual(canonical_json(value), '{"literal":"' + digits + '","n":-' + digits + "}")
        self.assertEqual(strict_json_loads("-0"), 0)
        for malformed in ("01", "-01", "+1", "1e3", "1.0"):
            with self.subTest(malformed=malformed), self.assertRaises(DeclarationError):
                strict_json_loads(malformed)
        self.assertEqual(getattr(sys, "get_int_max_str_digits", lambda: None)(), limit_before)

    def test_decimal_sum_crosses_input_digit_boundary_with_complete_custody(self):
        limit_before = getattr(sys, "get_int_max_str_digits", lambda: None)()
        for exponent in (4298, 4299):
            with self.subTest(exponent=exponent):
                n = 10**exponent
                original = declaration(
                    (entry("a", 6 * n, 6 * n), entry("b", 6 * n, 6 * n)),
                    (pool(capacity=n),),
                )
                # Build actual decimal JSON independently of the new encoder.
                data = declaration_to_data(declaration((entry("a"), entry("b"))))
                data["pools"][0]["capacity"] = "CAPACITY"
                for item in data["entries"]:
                    item["quantity"]["lower"] = "AMOUNT"
                    item["quantity"]["upper"] = "AMOUNT"
                payload = json.dumps(data).replace('"CAPACITY"', "1" + "0" * exponent)
                payload = payload.replace('"AMOUNT"', "6" + "0" * exponent)
                loaded = load_declaration(payload)
                self.assertEqual(loaded, original)
                report = read(loaded)
                native = report_to_data(report)
                self.assertEqual(native["pools"][0]["known_exposure_upper"], 12 * n)
                self.assertEqual(native["pools"][0]["headroom_lower"], -11 * n)
                encoded = canonical_json(native)
                self.assertIn('"known_exposure_upper":12' + "0" * exponent, encoded)
                self.assertEqual(strict_json_loads(encoded), native)
                self.assertEqual(
                    report_digest(report), hashlib.sha256(encoded.encode("utf-8")).hexdigest()
                )
                archive = archive_report(report)
                archived = canonical_json(archive)
                self.assertEqual(load_archive(archived), archive)
                self.assertEqual(report_to_data(replay_archive(archived)), native)
                envelope = strict_json_loads(canonical_json(report_envelope(report)))
                self.assertEqual(
                    envelope["native_status"],
                    {
                        key: native[key]
                        for key in ("read_state", "complete", "pools", "intake", "burdens")
                    },
                )
                self.assertEqual(envelope["report_ref"], report_digest(report))
                changed = copy.deepcopy(archive)
                changed["report"]["pools"][0]["known_exposure_upper"] += 1
                with self.assertRaises(DeclarationError):
                    replay_archive(rehash(changed))
        self.assertEqual(getattr(sys, "get_int_max_str_digits", lambda: None)(), limit_before)

    def test_cli_decimal_report_archive_envelope_and_replay(self):
        n = 10**4299
        value = declaration(
            (entry("a", 6 * n, 6 * n), entry("b", 6 * n, 6 * n)), (pool(capacity=n),)
        )
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            source.write_text(canonical_json(declaration_to_data(value)), encoding="utf-8")
            outputs = {}
            for verb in ("report", "archive", "envelope"):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "copper_line",
                        verb,
                        str(source),
                        "--as-of",
                        DAY.isoformat(),
                    ],
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                outputs[verb] = strict_json_loads(result.stdout)
            archive_path = Path(directory) / "archive.json"
            archive_path.write_text(canonical_json(outputs["archive"]), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "copper_line", "replay", str(archive_path)],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(strict_json_loads(result.stdout), outputs["report"])
            self.assertEqual(outputs["archive"]["report"], outputs["report"])
            self.assertEqual(
                outputs["envelope"]["native_status"],
                {
                    key: outputs["report"][key]
                    for key in ("read_state", "complete", "pools", "intake", "burdens")
                },
            )
            self.assertEqual(outputs["envelope"]["report_ref"], content_digest(outputs["report"]))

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

    def test_archive_cross_field_consistency_and_historical_policy_loading(self):
        original = archive_report(read(declaration()))

        def policy_registry_drift(archive):
            archive["policy"]["registry"][0]["requirement"] = "changed requirement"
            archive["policy"]["registry_digest"] = content_digest(archive["policy"]["registry"])

        def subject_drift(archive):
            archive["declaration"]["subject_id"] = "synthetic:other"
            archive["report"]["declaration"]["subject_id"] = "synthetic:other"

        mutations = (
            lambda a: a.update(review_date="2026-11-09"),
            lambda a: a["declaration"]["entries"][0].update(contested=True),
            subject_drift,
            lambda a: a["policy"].update(line_id="iron_line"),
            lambda a: a["policy"].update(native_version="9.0.0"),
            lambda a: a["policy"].update(declaration_schema="copper.declaration/999"),
            lambda a: a["policy"].update(report_schema="copper.report/999"),
            lambda a: a["policy"].update(evaluator_version="foreign/1.0"),
            lambda a: a["policy"].update(registry_version="foreign/1.0"),
            policy_registry_drift,
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                archive = copy.deepcopy(original)
                mutation(archive)
                with self.assertRaises(DeclarationError):
                    load_archive(rehash(archive))

        historical = copy.deepcopy(original)
        historical["policy"]["native_version"] = "0.2.0"
        historical["report"]["native_version"] = "0.2.0"
        historical["policy"]["evaluator_version"] = "copper.dimensioned-exposure/0.9"
        historical["report"]["evaluator_version"] = "copper.dimensioned-exposure/0.9"
        payload = rehash(historical)
        self.assertEqual(load_archive(payload)["policy"]["native_version"], "0.2.0")
        with self.assertRaises(DeclarationError):
            replay_archive(payload)

    def test_archive_validation_checks_report_pool_period_order(self):
        original = archive_report(read(declaration()))
        archive = copy.deepcopy(original)
        archive["report"]["pools"][0].update(period_start="2026-12-01", period_end="2026-11-01")
        with self.assertRaises(DeclarationError):
            load_archive(rehash(archive))

        same_day_entries = tuple(
            replace(
                item,
                period_start=DAY,
                period_end=DAY,
            )
            for item in declaration().entries
        )
        single_day = read(declaration(same_day_entries, (pool(period_start=DAY, period_end=DAY),)))
        payload = canonical_json(archive_report(single_day))
        self.assertEqual(load_archive(payload)["review_date"], DAY.isoformat())
        self.assertEqual(report_digest(replay_archive(payload)), report_digest(single_day))

    def test_checked_in_examples_archive_and_replay_after_validation_changes(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        for path in sorted(examples.glob("*.json")):
            with self.subTest(example=path.name):
                report = read(load_declaration(path.read_bytes()))
                archive = archive_report(report)
                self.assertEqual(load_archive(canonical_json(archive)), archive)
                self.assertEqual(
                    report_digest(replay_archive(canonical_json(archive))),
                    report_digest(report),
                )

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
