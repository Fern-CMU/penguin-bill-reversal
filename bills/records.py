"""Check the source before selecting rows. Do not filter on unused traits."""
import csv
import hashlib
import io
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = "species,island,bill_length_mm,bill_depth_mm,flipper_length_mm,body_mass_g,sex,year"
SPECIES = ("Adelie", "Chinstrap", "Gentoo")


@dataclass(frozen=True)
class Bill:
    species: str
    island: str
    length: float
    depth: float
    sex: str
    year: int


def parse(text):
    """Return complete bill pairs and the original CSV line numbers excluded."""
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != HEADER.split(","):
        raise ValueError("Unexpected CSV header")
    bills, missing = [], []
    for row in reader:
        if None in row or None in row.values() or row["species"] not in SPECIES:
            raise ValueError(f"Invalid record on line {reader.line_num}")
        if row["sex"] not in {"male", "female", "NA"} or row["year"] not in {"2007", "2008", "2009"}:
            raise ValueError(f"Invalid sex or year on line {reader.line_num}")
        pair = [None if row[k] == "NA" else float(row[k]) for k in ("bill_length_mm", "bill_depth_mm")]
        if any(x is not None and (not isfinite(x) or x <= 0) for x in pair):
            raise ValueError(f"Invalid dimension on line {reader.line_num}")
        if None in pair:
            missing.append(reader.line_num)
        else:
            bills.append(Bill(row["species"], row["island"], *pair, row["sex"], int(row["year"])))
    return bills, missing


def load(root=ROOT):
    digest, path = (root / "data/SHA256SUMS").read_text().split()
    data = (root / "data/penguins.csv").read_bytes()
    if path != "data/penguins.csv" or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source checksum mismatch")
    return parse(data.decode("utf-8"))
