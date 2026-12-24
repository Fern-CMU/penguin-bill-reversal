"""Independent check using exact differences between pairs of birds in each stratum.

For a group of size m, sum_{i<j} (x_i-x_j)(y_i-y_j) divided by m
equals its centered cross-product. Input measurements have one decimal
place or fewer. Use integer tenths of a millimetre and rational sums.
"""
import csv
import json
from fractions import Fraction
from itertools import combinations
from math import isclose, sqrt


def compare(observed, expected, label):
    if not isclose(float(observed), float(expected), rel_tol=0, abs_tol=6e-10):
        raise ValueError(f"Mismatch for {label} ({observed} vs {expected})")


def moments(records, strata):
    totals = [Fraction(0)] * 3
    cells = {}
    for item in records:
        fields = [] if strata == "none" else strata.split("+")
        key = tuple(item[field] for field in fields)
        point = tuple(Fraction(item[field])*10 for field in ("bill_length_mm", "bill_depth_mm"))
        if any(v.denominator != 1 for v in point):
            raise ValueError("Expected tenths of a millimetre")
        cells.setdefault(key, []).append(tuple(map(int, point)))
    for group in cells.values():
        xx = xy = yy = 0
        for (x, y), (u, v) in combinations(group, 2):
            xx += (x-u)**2
            xy += (x-u)*(y-v)
            yy += (y-v)**2
        for j, value in enumerate((xx, xy, yy)):
            totals[j] += Fraction(value, 100*len(group))
    return totals


def audit(root, out):
    with (root / "data/penguins.csv").open() as stream:
        all_rows = list(csv.DictReader(stream))
    pairs = [r for r in all_rows if "NA" not in (r["bill_length_mm"], r["bill_depth_mm"])]
    known = [r for r in pairs if r["sex"] != "NA"]
    species = ("Adelie", "Gentoo", "Chinstrap")
    cases = {"pooled": (pairs, "none"), "within_species": (pairs, "species"),
             "known_sex_within_species": (known, "species"),
             "within_species_and_sex": (known, "species+sex")}
    for name in species:
        cases[name] = ([r for r in pairs if r["species"] == name], "none")
    for name in (*species, "2007", "2008", "2009"):
        field = "species" if name in species else "year"
        sample = [r for r in pairs if r[field] != name]
        cases[f"omit_{name}_pooled"] = (sample, "none")
        cases[f"omit_{name}_within"] = (sample, "species")
    cross = {}
    with (out / "estimates.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            label = row["design"]
            if label not in cases:
                raise ValueError("Unexpected or repeated design")
            sample, strata = cases.pop(label)
            if row["strata"] != strata or int(row["n"]) != len(sample):
                raise ValueError(f"Wrong cohort for {label}")
            xx, xy, yy = moments(sample, strata)
            cross[label] = xy
            for key, value in dict(slope=xy/xx, r=xy/sqrt(xx*yy), sxx=xx, sxy=xy).items():
                compare(row[key], value, f"{label}.{key}")
    if cases:
        raise ValueError("Missing comparisons")
    cov = json.loads((out / "summary.json").read_text())["covariance_mm2"]
    total, within = cross["pooled"]/len(pairs), cross["within_species"]/len(pairs)
    for key, value in dict(total=total, within=within, between=total-within).items():
        compare(cov[key], value, key)
    print(f"Verified {len(cross)} comparisons and covariance terms by pairwise differences.")
