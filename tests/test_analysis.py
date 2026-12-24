"""Synthetic cases and regression tests for the frozen measurements."""
import csv
from pathlib import Path
import tempfile
import unittest

from bills.analysis import analyze
from bills.audit import audit
from bills.model import fit, partition, center
from bills.records import Bill, HEADER, ROOT, load, parse
from bills.scenarios import estimate


def bird(x, y, species="Gentoo"):
    return Bill(species, "Biscoe", x, y, "female", 2007)


class Inputs(unittest.TestCase):
    def test_keep_incomplete_sex(self):
        rows, lost = parse(HEADER + "\nGentoo,Biscoe,43,14,NA,NA,NA,2007")
        self.assertEqual((len(rows), lost), (1, []))

    def test_missing_bill(self):
        self.assertEqual(parse(HEADER + "\nAdelie,Dream,NA,17,180,3400,male,2009"), ([], [2]))

    def test_invalid_dimension(self):
        for x in ("NaN", "-3", "0", "inf"):
            with self.assertRaises(ValueError):
                parse(HEADER + f"\nAdelie,Dream,{x},17,180,3400,male,2009")

    def test_header(self):
        with self.assertRaises(ValueError):
            parse(HEADER.replace("mm", "cm"))

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "SHA256SUMS").write_bytes((ROOT / "data/SHA256SUMS").read_bytes())
            (data / "penguins.csv").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "checksum"):
                load(Path(tmp))


class Estimates(unittest.TestCase):
    def setUp(self):
        self.birds = [bird(1, 8), bird(2, 9), bird(7, 2, "Adelie"),
                      bird(8, 3, "Adelie"), bird(9, 4, "Adelie")]

    def test_negative_total_positive_within(self):
        self.assertLess(fit(self.birds)["slope"], 0)
        self.assertEqual(fit(self.birds, ("species",))["slope"], 1)

    def test_unequal_group_sizes(self):
        cov = partition(self.birds)
        self.assertAlmostEqual(cov["within"], 0.5)
        self.assertAlmostEqual(cov["total"], cov["between"] + cov["within"])

    def test_single_group(self):
        self.assertEqual(partition(self.birds[:2])["between"], 0)

    def test_constant(self):
        with self.assertRaises(ValueError):
            fit([bird(1, 3), bird(1, 4)])

    def test_order_invariance(self):
        self.assertEqual(fit(self.birds), fit(self.birds[::-1]))

    def test_intercept(self):
        sample = [bird(i, 100+2*i) for i in range(3, 7)]
        self.assertEqual(fit(sample)["slope"], 2)
        self.assertEqual(fit(sample)["r"], 1)

    def test_centering(self):
        xs = [x for b, x, y in center(self.birds, ("species",)) if b.species == "Gentoo"]
        self.assertEqual(xs, [-0.5, 0.5])

    def test_frozen_results(self):
        rows, lost = load()
        values = {r["design"]: r for r in estimate(rows)}
        self.assertEqual((len(rows), lost, len(values)), (342, [5, 273], 19))
        self.assertAlmostEqual(values["pooled"]["slope"], -0.08502128)
        self.assertAlmostEqual(values["within_species"]["slope"], 0.19989428)
        for name in ("known_sex_within_species", "within_species_and_sex"):
            self.assertEqual(values[name]["n"], 333)
        for year in (2007, 2008, 2009):
            self.assertLess(values[f"omit_{year}_pooled"]["slope"], 0)
            self.assertGreater(values[f"omit_{year}_within"]["slope"], 0)

    def test_audit_detects_altered_slope(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            analyze(out)
            f = out / "estimates.tsv"
            with f.open() as stream:
                rows = list(csv.reader(stream, delimiter="\t"))
            rows[1][rows[0].index("slope")] = "0"
            with f.open("w") as stream:
                csv.writer(stream, delimiter="\t").writerows(rows)
            with self.assertRaisesRegex(ValueError, "pooled.slope"):
                audit(ROOT, out)
