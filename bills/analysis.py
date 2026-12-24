"""Write machine-readable estimates. Nothing is rounded until serialization."""
import csv
import json
from statistics import fmean

from .model import groups, partition
from .records import ROOT, load
from .scenarios import estimate


def table(path, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})


def analyze(out):
    rows, missing = load()
    out.mkdir(parents=True, exist_ok=True)
    table(out / "estimates.tsv", estimate(rows))
    centroids = []
    for (species,), group in groups(rows, ("species",)).items():
        centroids.append(dict(species=species, n=len(group), length_mm=fmean(b.length for b in group),
                              depth_mm=fmean(b.depth for b in group)))
    table(out / "centroids.tsv", centroids)
    summary = dict(source_rows=len(rows)+len(missing), complete_pairs=len(rows),
                   excluded_csv_lines=missing, sex_missing_in_pairs=sum(b.sex == "NA" for b in rows),
                   covariance_mm2={k: round(v, 10) for k, v in partition(rows).items()})
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    analyze(ROOT / "build")
