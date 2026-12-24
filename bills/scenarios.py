"""Design comparisons with explicit denominators and matched complete cases."""
from .model import fit, groups


def designs(rows):
    yield "pooled", rows, ()
    for (label,), sample in groups(rows, ("species",)).items():
        yield label, sample, ()
    yield "within_species", rows, ("species",)
    known = [b for b in rows if b.sex != "NA"]
    yield "known_sex_within_species", known, ("species",)
    yield "within_species_and_sex", known, ("species", "sex")
    for field in ("year", "species"):
        for value in sorted({getattr(b, field) for b in rows}):
            sample = [b for b in rows if getattr(b, field) != value]
            yield f"omit_{value}_pooled", sample, ()
            yield f"omit_{value}_within", sample, ("species",)


def estimate(rows):
    for name, sample, keys in designs(rows):
        result = fit(sample, keys)
        yield dict(design=name, strata="+".join(keys) or "none", **result)
