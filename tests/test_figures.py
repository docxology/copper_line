from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from copper_line import strict_json_loads
from copper_line.figures import build_all
from test_allocation import DAY, declaration, entry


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
            build_all(output, declaration=declaration((entry(lower=10, upper=10),)), as_of=DAY, rasterize=False)
            second = (output / "copper-exposure.svg").read_bytes()
            self.assertNotEqual(first, second)
            self.assertIn("COPPER_LIMIT_EXCEEDED", " ".join(ElementTree.fromstring(second).itertext()))
            manifest = strict_json_loads((output / "figure_registry.json").read_bytes())
            self.assertEqual(manifest["cover"]["format"], "deterministic SVG")
            self.assertFalse(any(output.glob("*.png")))
            self.assertFalse(any(output.glob("*.provenance.json")))
