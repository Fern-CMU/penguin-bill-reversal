"""Run all stages without altering the versioned reference outputs."""
import argparse
import hashlib

from .analysis import analyze
from .audit import audit
from .chart import draw
from .records import ROOT
from .report import render

REFERENCE = ("centroids.tsv", "estimates.tsv", "summary.json", "bills.svg")


def build(out):
    analyze(out)
    audit(ROOT, out)
    draw(out)
    (out / "report.html").write_text(render(out), encoding="utf-8")


def verify(out, expected):
    changed = [name for name in REFERENCE if (out / name).read_bytes() != (expected / name).read_bytes()]
    digest = hashlib.sha256((out / "report.html").read_bytes()).hexdigest()
    if digest != (expected / "report.sha256").read_text().strip():
        changed.append("report.html")
    if changed:
        raise ValueError("Reference mismatch in " + ", ".join(changed))
    print("All five outputs match the reviewed files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Compare against versioned results")
    args = parser.parse_args()
    out = ROOT / "build"
    build(out)
    if args.verify:
        verify(out, ROOT / "results")


if __name__ == "__main__":
    main()
