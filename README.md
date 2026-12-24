# Penguin bill reversal

**Do penguins with longer bills also have deeper bills?** In these 342 adult
penguins, each species shows a positive relationship. Pooling the same birds
gives a negative slope. This is a regression example of Simpson’s paradox.

[中文说明](README.zh-CN.md) · [Source and licence](data/README.md) · [All 19 fits](results/estimates.tsv) · [Species means](results/centroids.tsv)

![The same bill measurements shown with a falling pooled regression and three rising species regressions](results/bills.svg)

## What changed?

The response is bill depth in mm. The predictor is bill length in mm.
A slope describes the fitted difference in depth per extra millimetre of length.

| Comparison | Birds | Slope | Pearson r |
|---|---:|---:|---:|
| Pooled | 342 | −0.085 | −0.235 |
| Adélie | 151 | +0.179 | +0.391 |
| Chinstrap | 68 | +0.222 | +0.654 |
| Gentoo | 123 | +0.205 | +0.643 |
| Common slope within species | 342 | +0.200 | +0.528 |

The average Gentoo bill was longer (47.50 vs 38.79 mm) and shallower
(14.98 vs 18.35 mm) than the average Adélie bill. This contrast pulls
the pooled line down. Chinstrap penguins also had long bills (48.83 mm)
but a mean depth of 18.42 mm.

The covariance of length and depth makes the sign flip explicit. With a
common denominator of 342, the **within-species contribution** was
+1.7359 mm². The **between-species contribution** was −4.2627 mm².
Together they give −2.5268 mm². Since the variance of length is positive,
the pooled regression slope has the same sign as that total.

## Which conclusions hold up?

- **Year.** Dropping each of 2007, 2008 and 2009 in turn left the pooled
  slope negative (−0.094 to −0.076) and the common within-species slope
  positive (+0.192 to +0.209).
- **Species mix.** Excluding Gentoo gave a pooled slope of +0.060.
  Excluding Adélie gave +0.304. Excluding Chinstrap left −0.212.
  Consequently the pooled sign depends on which species enter the comparison.
- **Recorded sex.** On the same 333 complete records with known sex, the
  common slope was +0.2004 after centering by species and +0.0674 after
  centering by species and sex jointly. Nine birds with missing sex remain
  in the main analysis. Neither comparison identifies a causal effect of sex.

## Reproduce offline

Use Python 3.11+ and Make at the repository root. Only the standard library is required.

~~~sh
make verify
~~~

Without Make, run `python3 -m bills --verify` for the analysis and reference
checks, and `python3 -m unittest discover -s tests` for the tests.
Open **build/report.html** in a browser to explore the omission tables.
The same command rebuilds [the chart](results/bills.svg), [estimates](results/estimates.tsv),
[centroids](results/centroids.tsv) and [sample accounting](results/summary.json).
Run `make analyze` to regenerate without reference comparison.
The [CI workflow](.github/workflows/reproduce.yml) runs offline checks
on Python 3.11–3.13. Manual dispatch adds an upstream byte comparison.

## Methods and boundaries

1. [Read the checked snapshot](bills/records.py) from Palmer Station LTER and
   K. Gorman via [palmerpenguins](https://allisonhorst.github.io/palmerpenguins/)
   (CC0). Of 344 rows, two lack both bill measurements. No values are imputed.
2. [Fit ordinary least squares](bills/model.py) with an intercept. The common
   within-species slope allows each species its own intercept. Subtract
   each species mean from both variables and divide the sum of centered
   cross-products by the centered length sum of squares. This weights species
   slopes by their within-species length sums of squares. The reported r for
   grouped models is the correlation of the centered variables.
3. [Refit the models](bills/scenarios.py) after each omission. Recompute all
   means using retained birds. The sensitivity comparisons describe composition
   and do not constitute out-of-sample prediction tests.
4. [Audit independently](bills/audit.py) using pairwise differences in integer
   tenths of a millimetre. For a group of size m, the sum of products of
   pairwise differences over unordered pairs, divided by m, equals the
   centered cross-product. This verifies slopes, correlations, counts and
   covariance components without relying on the regression code.

The measurements cover adult birds around the Palmer Archipelago in three
field seasons. Species and island are unevenly represented. The simplified
table lacks nest and individual identifiers. These descriptive slopes do
not establish growth in one bird, population-wide effects or causation.
No independence-based significance tests were used.
