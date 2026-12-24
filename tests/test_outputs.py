"""Guard against chart truncation, omitted rows and stale reports."""
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from bills.__main__ import build, verify
from bills.records import ROOT


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.out = Path(cls.folder.name)
        build(cls.out)
        cls.page = (cls.out / "report.html").read_text(encoding="utf-8")

    def test_coordinates(self):
        svg = ET.parse(self.out / "bills.svg")
        points = svg.findall(".//{*}circle")[3:]  # skip legend
        self.assertEqual(len(points), 684)
        for i in (0, 1):
            for point in points[i*342:(i+1)*342]:
                self.assertTrue(86 <= float(point.get("cx"))-585*i <= 582)
                self.assertTrue(245 <= float(point.get("cy")) <= 555)

    def test_embedded_figure(self):
        self.assertIn((self.out / "bills.svg").read_text(encoding="utf-8"), self.page)
        self.assertIn("333", self.page)

    def test_two_tables_and_no_scripts(self):
        parser = Elements()
        parser.feed(self.page)
        self.assertEqual(parser.tags.count("table"), 2)
        self.assertEqual(parser.tags.count("tr"), 10)
        self.assertNotIn("script", parser.tags)

    def test_covariance_components(self):
        cov = json.loads((self.out / "summary.json").read_text())["covariance_mm2"]
        self.assertAlmostEqual(cov["within"] + cov["between"], cov["total"])
        self.assertGreater(cov["within"], 0)
        self.assertLess(cov["total"], 0)

    def test_reference_check_fails_for_stale_html(self):
        with TemporaryDirectory() as folder:
            dst = Path(folder)
            for file in self.out.iterdir():
                (dst / file.name).write_bytes(file.read_bytes())
            (dst / "report.html").write_text("stale")
            with self.assertRaisesRegex(ValueError, "report.html"):
                verify(dst, ROOT / "results")
