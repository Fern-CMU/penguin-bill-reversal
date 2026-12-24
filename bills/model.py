"""OLS with intercept and a decomposition into within and between group components."""
from collections import defaultdict
from math import fsum, sqrt
from statistics import fmean


def groups(rows, keys):
    out = defaultdict(list)
    for row in rows:
        out[tuple(getattr(row, key) for key in keys)].append(row)
    return dict(sorted(out.items()))


def center(rows, keys=()):
    """No keys centers on the grand means. Otherwise use one mean per stratum."""
    for members in groups(rows, keys).values():
        x = fmean(b.length for b in members)
        y = fmean(b.depth for b in members)
        for b in members:
            yield b, b.length - x, b.depth - y


def fit(rows, keys=()):
    """With keys, regress the residuals of both measurements on their group means."""
    pairs = list(center(rows, keys))
    xx = fsum(x*x for _, x, y in pairs)
    yy = fsum(y*y for _, x, y in pairs)
    xy = fsum(x*y for _, x, y in pairs)
    if not xx or not yy:
        raise ValueError("Both dimensions must vary after centering")
    return dict(n=len(rows), slope=xy/xx, r=xy/sqrt(xx*yy), sxx=xx, sxy=xy)


def partition(rows, keys=("species",)):
    """Weight centroid offsets by group size. All terms use the same denominator."""
    grand_x = fmean(b.length for b in rows)
    grand_y = fmean(b.depth for b in rows)
    between = fsum(len(group) * (fmean(b.length for b in group) - grand_x)
                   * (fmean(b.depth for b in group) - grand_y)
                   for group in groups(rows, keys).values())
    raw, within = fit(rows), fit(rows, keys)
    return dict(within=within["sxy"]/len(rows), between=between/len(rows),
                total=raw["sxy"]/len(rows))
