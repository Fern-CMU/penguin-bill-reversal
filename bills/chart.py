"""Draw the same points twice with a shared scale and different fitted lines."""
import csv
from statistics import fmean

from .model import groups
from .records import ROOT, load

INK = "#172f46"
MUTED = "#485e71"
PALETTE = {"Adelie": "#047d71", "Chinstrap": "#b74712", "Gentoo": "#5650ac"}
NAMES = {"Adelie": "Adélie", "Chinstrap": "Chinstrap", "Gentoo": "Gentoo"}


def render(rows, estimates):
    """Use data bounds for each line so no fit extends past observed lengths."""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1210 795" '
           'width="1210" height="795" role="img" aria-labelledby="title desc">',
           '<title id="title">Penguin bill length and depth by species</title>',
           '<desc id="desc">The pooled regression slopes down. The three separate lines '
           'slope up. Both panels show the same complete bill measurements.</desc>',
           '<rect width="1210" height="795" fill="#fafbf9"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, content, size=16, color=INK, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{content}</text>')

    def line(a, b, c, d, color="#dce3e5", w=1):
        svg.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" '
                   f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')

    def point(x, y, color, tag):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" '
                   f'fill-opacity="0.56" stroke="{color}" stroke-width=".6"><title>{tag}</title></circle>')

    def slope(key):
        return float(estimates[key]["slope"])

    label(43, 40, "PALMER ARCHIPELAGO     /     2007–2009", 15, "#047368", 700)
    label(1166, 40, f"{len(rows)} COMPLETE PAIRS     /     3 SPECIES", 15, MUTED, 700, "end")
    label(41, 92, "Longer bills, deeper bills? It depends on the comparison.", 33, INK, 700)
    label(43, 129, "Each panel shows the same penguins. Only the grouping of the fitted lines changes.", 18, MUTED)
    cohorts = groups(rows, ("species",))
    for i, (name, color) in enumerate(PALETTE.items()):
        x = 47 + i*225
        point(x, 164, color, NAMES[name])
        label(x+14, 170, f'{NAMES[name]}  ·  {len(cohorts[name,])}', 16, color, 700)
    label(1166, 170, "Slope = mm of bill depth per mm of length", 15, MUTED, 400, "end")

    for i, start in enumerate((86, 671)):
        def px(x):
            return start + (x-30)*15.5

        def py(y):
            return 555 - (y-12)*31

        label(start, 218, ("All species pooled", "Separate fits by species")[i], 21, INK, 700)
        svg.append(f'<rect x="{start}" y="245" width="496" height="310" fill="white"/>')
        for x in range(30, 63, 5):
            line(px(x), 245, px(x), 555)
            label(px(x), 580, x, 15, MUTED, 400, "middle")
        for y in range(12, 23, 2):
            line(start, py(y), start+496, py(y))
            label(start-12, py(y)+5, y, 15, MUTED, 400, "end")
        label(start+248, 609, "Bill length (mm)", 16, MUTED, 400, "middle")
        svg.append(f'<text transform="translate({start-51},400) rotate(-90)" '
                   f'text-anchor="middle" font-size="16" fill="{MUTED}">Bill depth (mm)</text>')
        for b in rows:
            point(px(b.length), py(b.depth), PALETTE[b.species],
                  f"{NAMES[b.species]}, {b.year} · {b.length:.1f} × {b.depth:.1f} mm")
        for (key,), subset in (cohorts if i else {("pooled",): rows}).items():
            lengths = [b.length for b in subset]
            beta = slope(key)
            intercept = fmean(b.depth for b in subset) - beta*fmean(lengths)
            ends = [v for x in (min(lengths), max(lengths)) for v in (px(x), py(intercept+beta*x))]
            line(*ends, "white", 7)
            line(*ends, PALETTE.get(key, INK), 3.8)
    label(86, 652, f'Pooled slope   {slope("pooled"):+.3f}', 18, INK, 700)
    for x, key in zip((639, 810, 1017), PALETTE):
        label(x, 652, f'{NAMES[key]} {slope(key):+.3f}', 16, PALETTE[key], 700)
    line(42, 681, 1168, 681)
    label(42, 718, f'After subtracting species means, the common within-species slope is {slope("within_species"):+.3f}.',
          19, INK, 700)
    label(42, 750, "These are associations among adult birds. A fitted line does not describe growth in an individual.", 16, MUTED)
    label(42, 778, "Source: Palmer Station LTER and K. Gorman via palmerpenguins (CC0). Overlapping points are retained.", 14, MUTED)
    return "\n".join(svg + ["</g>", "</svg>", ""])


def draw(folder):
    with (folder / "estimates.tsv").open() as stream:
        estimates = {row["design"]: row for row in csv.DictReader(stream, delimiter="\t")}
    (folder / "bills.svg").write_text(render(load()[0], estimates), encoding="utf-8")


if __name__ == "__main__":
    draw(ROOT / "build")
