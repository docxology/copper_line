from dataclasses import replace
import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from copper_line import (
    AllocationDeclaration,
    declaration_to_data,
    canonical_json,
    read_allocation,
    strict_json_loads,
)
from copper_line.figures import build_all, main
from test_allocation import DAY, declaration, entry, pool


class FigureTests(unittest.TestCase):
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
        for forbidden in ("\u0000", "\ufffe"):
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
            patch("copper_line.figures.shutil.which", return_value=None),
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
