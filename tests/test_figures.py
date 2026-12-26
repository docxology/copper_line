from dataclasses import replace
import hashlib
from pathlib import Path
import os
import shutil
import tempfile
import unittest
import unicodedata
from unittest.mock import patch
from xml.etree import ElementTree

from copper_line import (
    AllocationDeclaration,
    declaration_to_data,
    canonical_json,
    load_declaration,
    read_allocation,
    report_to_data,
    strict_json_loads,
)
from copper_line.figures import build_all, main
from test_allocation import DAY, declaration, entry, pool


class FigureTests(unittest.TestCase):
    def test_tracked_manuscript_svg_plates_match_builder_bytes(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "finite-time.json"
        tracked_dir = source.parents[1] / "docs" / "manuscript" / "figures"
        tracked = {path.name: path.read_bytes() for path in tracked_dir.glob("*.svg")}
        self.assertEqual(set(tracked), {"copper-line-cover.svg", "copper-exposure.svg"})
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build_all(
                output,
                declaration=load_declaration(source.read_bytes()),
                as_of=DAY,
                rasterize=False,
            )
            built = {path.name: path.read_bytes() for path in output.glob("*.svg")}
        self.assertEqual(built, tracked)

    def test_worked_cover_uses_fixture_amounts_and_labels_partial_exposure(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "finite-time.json"
        original = load_declaration(path.read_bytes())
        use, remaining = original.entries
        variants = (
            (
                original,
                "Recorded use: [2, 2]",
                "Remaining: [5, 5]",
                "Exposure [7, 7]",
                "Headroom [1, 1]",
            ),
            (
                replace(original, entries=(use, replace(remaining, quantity=None))),
                "Recorded use: [2, 2]",
                "Remaining: unknown",
                "Known subtotal [2, 2]",
                "Headroom unavailable",
            ),
        )
        namespace = {"svg": "http://www.w3.org/2000/svg"}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for submitted, *expected in variants:
                with self.subTest(expected=expected):
                    registry = build_all(output, declaration=submitted, as_of=DAY, rasterize=False)
                    document = ElementTree.fromstring(
                        (output / "copper-line-cover.svg").read_bytes()
                    )
                    labels = [text.text for text in document.findall(".//svg:text", namespace)]
                    self.assertIn("01  Declare", labels)
                    self.assertIn("02  Add within the pool", labels)
                    self.assertIn("03  Read the evidence", labels)
                    for value in expected:
                        self.assertIn(value, labels)
                        self.assertIn(value, registry["cover"]["alt_text"])
                    exposure = next(
                        entry
                        for entry in registry["figures"]
                        if entry["figure_id"] == "copper-exposure"
                    )
                    self.assertIn("Capacity: 8", exposure["alt_text"])
                    self.assertIn("Unit: person-hour", exposure["alt_text"])

    def test_svg_output_changes_with_native_capacity_finding(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build_all(output, declaration=declaration(), as_of=DAY, rasterize=False)
            first = (output / "copper-exposure.svg").read_bytes()
            document = ElementTree.fromstring(first)
            rendered = " ".join(document.itertext())
            self.assertIn("COPPER_WITHIN_DECLARED_LIMIT", rendered)
            self.assertIn("[7, 7]", rendered)
            build_all(
                output,
                declaration=declaration((entry(lower=10, upper=10),)),
                as_of=DAY,
                rasterize=False,
            )
            second = (output / "copper-exposure.svg").read_bytes()
            self.assertNotEqual(first, second)
            self.assertIn(
                "COPPER_LIMIT_EXCEEDED", " ".join(ElementTree.fromstring(second).itertext())
            )
            manifest = strict_json_loads((output / "figure_registry.json").read_bytes())
            self.assertEqual(manifest["cover"]["format"], "deterministic SVG")
            self.assertFalse(any(output.glob("*.png")))
            self.assertFalse(any(output.glob("*.provenance.json")))

    def test_native_json_text_cannot_claim_unrenderable_svg(self):
        for forbidden in ("\u0000", "\ufffe", "\u000b", "\u000c"):
            with (
                self.subTest(forbidden=repr(forbidden)),
                tempfile.TemporaryDirectory() as directory,
            ):
                identity = "time" + forbidden
                value = declaration(
                    tuple(replace(item, pool_id=identity) for item in declaration().entries),
                    (pool(pool_id=identity),),
                )
                self.assertEqual(read_allocation(value, as_of=DAY).pools[0].pool_id, identity)
                output = Path(directory)
                with self.assertRaises(ValueError):
                    build_all(output, declaration=value, as_of=DAY, rasterize=False)
                self.assertFalse((output / "figure_registry.json").exists())
                self.assertFalse(any(output.glob("*.svg")))

    def test_unicode_whitespace_display_ids_escape_and_do_not_collide(self):
        variants = (
            "pool a",
            "pool\u00a0a",
            "pool\u1680a",
            "pool\u2003a",
            "pool\u2028a",
            "pool\u202fa",
            "pool\u3000a",
        )
        expected = {
            "pool a": "pool a",
            "pool\u00a0a": "pool\\u00a0a",
            "pool\u1680a": "pool\\u1680a",
            "pool\u2003a": "pool\\u2003a",
            "pool\u2028a": "pool\\u2028a",
            "pool\u202fa": "pool\\u202fa",
            "pool\u3000a": "pool\\u3000a",
        }
        namespace = {"svg": "http://www.w3.org/2000/svg"}
        observed = {}
        for identity in variants:
            value = declaration(
                tuple(
                    replace(item, pool_id=identity, unit=identity) for item in declaration().entries
                ),
                (pool(pool_id=identity, unit=identity),),
            )
            with tempfile.TemporaryDirectory() as directory:
                output = Path(directory)
                build_all(output, declaration=value, as_of=DAY, rasterize=False)
                for filename in ("copper-exposure.svg", "copper-line-cover.svg"):
                    document = ElementTree.fromstring((output / filename).read_bytes())
                    labels = [
                        "".join(text.itertext())
                        for text in document.findall(".//svg:text", namespace)
                    ]
                    shown = expected[identity]
                    self.assertIn("Pool: " + shown, labels)
                    self.assertIn("Unit: " + shown, labels)
                    description = document.find("svg:desc", namespace).text
                    self.assertIn("Pool: " + shown, description)
                    self.assertIn("Unit: " + shown, description)
                    observed.setdefault(filename, set()).add((tuple(labels), description))
        self.assertEqual(set(observed), {"copper-exposure.svg", "copper-line-cover.svg"})
        for filename, seen in observed.items():
            self.assertEqual(len(seen), len(variants), filename)

    def test_display_ids_with_whitespace_and_backslashes_do_not_collide(self):
        variants = ("pool a", "pool\na", "pool\ta", "pool  a", "pool\\ta")
        expected = {
            "pool a": "pool a",
            "pool\na": "pool\\na",
            "pool\ta": "pool\\ta",
            "pool  a": "pool  a",
            "pool\\ta": "pool\\\\ta",
        }
        namespace = {"svg": "http://www.w3.org/2000/svg"}

        def rendered_svg(path):
            document = ElementTree.fromstring(path.read_bytes())
            labels = [
                "".join(text.itertext()) for text in document.findall(".//svg:text", namespace)
            ]
            return labels, document.find("svg:desc", namespace).text

        def svg_whitespace(text):
            for token in ("\r\n", "\r", "\n", "\t"):
                text = text.replace(token, " ")
            return text

        observed = {}
        for identity in variants:
            value = declaration(
                tuple(
                    replace(item, pool_id=identity, unit=identity) for item in declaration().entries
                ),
                (pool(pool_id=identity, unit=identity),),
            )
            with tempfile.TemporaryDirectory() as directory:
                output = Path(directory)
                build_all(output, declaration=value, as_of=DAY, rasterize=False)
                exposure_labels, exposure_desc = rendered_svg(output / "copper-exposure.svg")
                cover_labels, cover_desc = rendered_svg(output / "copper-line-cover.svg")
                shown = expected[identity]
                self.assertIn("Pool: " + shown, exposure_labels)
                self.assertIn("Unit: " + shown, exposure_labels)
                self.assertIn("Pool: " + shown, cover_labels)
                self.assertIn("Unit: " + shown, cover_labels)
                self.assertIn("Pool: " + shown, exposure_desc)
                self.assertIn("Pool: " + shown, cover_desc)
                observed[identity] = tuple(
                    svg_whitespace(item)
                    for item in (
                        *exposure_labels,
                        exposure_desc,
                        *cover_labels,
                        cover_desc,
                    )
                )
        self.assertEqual(len(set(observed.values())), len(variants))

    def test_xml_metacharacters_and_supplementary_unicode_remain_renderable(self):
        identity = "time&A<capacity>café𐀀"
        value = declaration(
            tuple(replace(item, pool_id=identity) for item in declaration().entries),
            (pool(pool_id=identity),),
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build_all(output, declaration=value, as_of=DAY, rasterize=False)
            rendered = " ".join(
                ElementTree.fromstring((output / "copper-exposure.svg").read_bytes()).itertext()
            )
            self.assertIn(identity, rendered)

    def test_long_pool_and_unit_keep_findings_visible_and_exact(self):
        namespace = {"svg": "http://www.w3.org/2000/svg"}
        identity = "W<&𐀀" * 100
        unit = "資源W" * 100
        value = declaration(
            (
                entry(pool_id=identity, unit=unit, lower=10, upper=10),
                entry("unknown", pool_id=identity, unit=unit, quantity=None),
            ),
            (pool(pool_id=identity, unit=unit),),
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build_all(output, declaration=value, as_of=DAY, rasterize=False)
            document = ElementTree.fromstring((output / "copper-exposure.svg").read_bytes())
            texts = document.findall(".//svg:text", namespace)
            logical = ["".join(text.itertext()) for text in texts]
            self.assertIn("Pool: " + identity, logical)
            self.assertIn("Unit: " + unit, logical)
            self.assertIn("State: COPPER_LIMIT_EXCEEDED", logical)
            self.assertIn("Exposure complete: false", logical)
            self.assertIn("Accounting period (inclusive): 2026-11-01 to 2026-11-30", logical)
            description = document.find("svg:desc", namespace).text
            self.assertIn(identity, description)
            self.assertIn(unit, description)
            width = float(document.attrib["width"])
            height = float(document.attrib["height"])
            for text in texts:
                size = float(text.attrib["font-size"])
                # Fixed readable font floor, never shrinking dynamic values to fit.
                self.assertGreaterEqual(size, 17)
                spans = text.findall("svg:tspan", namespace) or [text]
                for span in spans:
                    columns = sum(
                        2 if unicodedata.east_asian_width(c) in ("W", "F") else 1
                        for c in (span.text or "")
                    )
                    self.assertLessEqual(float(span.attrib["x"]) + columns * size, width - 48)
                    self.assertLess(float(span.attrib["y"]) + size, height - 18)

    def test_decimal_quantities_remain_complete_in_visible_svg(self):
        n = 10**4999
        value = declaration(
            (entry("a", 6 * n, 6 * n), entry("b", 6 * n, 6 * n)), (pool(capacity=n),)
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            registry = build_all(output, declaration=value, as_of=DAY, rasterize=False)
            document = ElementTree.fromstring((output / "copper-exposure.svg").read_bytes())
            namespace = {"svg": "http://www.w3.org/2000/svg"}
            logical = [
                "".join(text.itertext()) for text in document.findall(".//svg:text", namespace)
            ]
            self.assertIn("Capacity: 1" + "0" * 4999, logical)
            self.assertIn("Known exposure [12" + "0" * 4999 + ", 12" + "0" * 4999 + "]", logical)
            self.assertIn("Headroom [-11" + "0" * 4999 + ", -11" + "0" * 4999 + "]", logical)
            self.assertEqual(
                registry["native_report_digest"],
                hashlib.sha256(
                    canonical_json(report_to_data(read_allocation(value, as_of=DAY))).encode(
                        "utf-8"
                    )
                ).hexdigest(),
            )

    def test_empty_reading_and_svg_cli_preserve_no_allocation(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            source = output / "input.json"
            source.write_text(
                canonical_json(
                    declaration_to_data(AllocationDeclaration("synthetic:empty", (), ()))
                ),
                encoding="utf-8",
            )
            assert (
                main(
                    [str(source), "--as-of", DAY.isoformat(), "--output", str(output), "--svg-only"]
                )
                == 0
            )
            text = " ".join(
                ElementTree.fromstring((output / "copper-exposure.svg").read_bytes()).itertext()
            )
            assert "COPPER_NO_ALLOCATION" in text
            assert "No declared resource pools" in text
            assert not (output / "copper-exposure.png").exists()

    def test_missing_renderer_does_not_claim_raster_registry(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(
                os.environ,
                {"COPPER_LINE_RSVG_CONVERT": str(Path(directory) / "nonexistent-renderer")},
            ),
        ):
            output = Path(directory)
            with self.assertRaises(RuntimeError):
                build_all(output, declaration=declaration(), as_of=DAY)
            self.assertFalse((output / "figure_registry.json").exists())
            self.assertFalse(any(output.glob("*.png")))

    @unittest.skipUnless(
        shutil.which("rsvg-convert"), "real librsvg is optional for unit-test hosts"
    )
    def test_real_librsvg_outputs_bind_svg_png_and_native_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            registry = build_all(output, declaration=declaration(), as_of=DAY)
            for figure in registry["figures"]:
                png = (output / figure["filename"]).read_bytes()
                svg = (output / (figure["figure_id"] + ".svg")).read_bytes()
                provenance = strict_json_loads((output / figure["raster_provenance"]).read_bytes())
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(provenance["svg_sha256"], hashlib.sha256(svg).hexdigest())
                self.assertEqual(provenance["png_sha256"], hashlib.sha256(png).hexdigest())
                self.assertEqual(provenance["report_digest"], registry["native_report_digest"])
                self.assertIn("rsvg-convert", provenance["renderer"]["version"])

    @unittest.skipUnless(
        shutil.which("rsvg-convert"), "real librsvg is optional for unit-test hosts"
    )
    def test_svg_only_rebuild_invalidates_only_owned_rasters(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            prior = build_all(output, declaration=declaration(), as_of=DAY)
            unrelated = {
                "caller.png": b"caller image",
                "caller.provenance.json": b'{"caller":true}',
                "notes.txt": b"caller note",
            }
            for name, contents in unrelated.items():
                (output / name).write_bytes(contents)
            current = build_all(
                output,
                declaration=declaration((entry(lower=10, upper=10),)),
                as_of=DAY,
                rasterize=False,
            )
            self.assertNotEqual(prior["native_report_digest"], current["native_report_digest"])
            for figure in current["figures"]:
                identity = figure["figure_id"]
                self.assertTrue((output / (identity + ".svg")).is_file())
                self.assertFalse((output / (identity + ".png")).exists())
                self.assertFalse((output / (identity + ".provenance.json")).exists())
                self.assertEqual(figure["filename"], identity + ".svg")
            self.assertEqual(
                strict_json_loads((output / "figure_registry.json").read_bytes()), current
            )
            for name, contents in unrelated.items():
                self.assertEqual((output / name).read_bytes(), contents)

    @unittest.skipUnless(
        shutil.which("rsvg-convert"), "real librsvg is optional for unit-test hosts"
    )
    def test_failed_raster_rebuild_leaves_no_old_publication_claim(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            prior = build_all(output, declaration=declaration(), as_of=DAY)
            with patch.dict(
                os.environ, {"COPPER_LINE_RSVG_CONVERT": str(output / "nonexistent-renderer")}
            ):
                with self.assertRaises(RuntimeError):
                    build_all(
                        output,
                        declaration=declaration((entry(lower=10, upper=10),)),
                        as_of=DAY,
                    )
            self.assertFalse((output / "figure_registry.json").exists())
            for figure in prior["figures"]:
                identity = figure["figure_id"]
                self.assertFalse((output / (identity + ".png")).exists())
                self.assertFalse((output / (identity + ".provenance.json")).exists())
