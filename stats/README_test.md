# Summary statistics and hypothesis tests

Descriptions of samples, tests, correlations, contingency tables, transformations and resampling, as `scipy.stats` and `scipy.stats.contingency` have them. The code is in the files that start with `sum_` and `test_`.

```blood
let old = nd.list([20.4f64, 25.2, 28.1, 24.7, 19.8, 30.0, 21.3])
let new = nd.list([22.9f64, 31.4, 29.9, 33.0, 27.5, 30.8, 29.1])
let t = stats.ttest_ind(new, old, stats.TtestInd { equal_var: false })
let range = t.confidence_interval()
let u = stats.mannwhitneyu(new, old)
let mean = stats.bootstrap([old], { x => nd.mean_of(x[0]) }, stats.Bootstrap { rng: .Some(nprand.default_rng(1)) })
```

Here `t.pvalue.data[0]` is 0.0241, `range` goes from 0.78 to 9.24 and `u.pvalue.data[0]` is 0.0379.

## What differs

- Options stand in a struct, `TtestInd { equal_var: false }`. `along: Along { axis, nan, keepdims }` holds the three that most functions share. The policy "raise" for nan is not there.
- Without a generator, resampling starts from the seed 0, so an answer does not change from run to run. With the same seed the resamples are those of scipy.
- `ks_1samp` and `ks_2samp` do the work of `kstest`. A distribution is given as a `Continuous` or as a closure.
- `goodness_of_fit` and `ppcc_max` take a closure that fits or makes the distribution. `goodness_of_fit_by` takes a statistic of your own, `binned_statistic_by` and `weightedtau_by` a function of your own.
- `PowerSearch` replaces the `optimizer` and `brack` of the Box-Cox and Yeo-Johnson functions. To have both powers of `method="all"`, call twice.
- `barnard_exact` and `boschloo_exact` search a grid and refine its best places. `dunnett` integrates and draws no random numbers.
- To bin again with the same bins, give the edges of the first result.

## Not here

- `float32`, `longdouble`, object and complex numbers, masked arrays (`mstats`), array API backends, deprecated names and plotting.
- Statistics with several values in `bootstrap`, and sparse tables in `crosstab`.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions. More cases cover each function with at least 10 calls and its options: edges, nan, ties, random numbers with seeds, larger sizes.

| | Calls | Same | scipy is wrong | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| scipy's tests | 17,166 | 16,697 | 35 | 434 | 0 |
| Own cases | 5,558 | 5,552 | 6 | 0 | 0 |

scipy's answer is wrong for `weightedtau` of nothing but nans (32), `spearmanr` with a correlation just above 1 (2), `skew` of equal numbers (1), `tvar`, `tstd` and `tsem` with an infinity (3) and the Box-Cox power of two numbers (3).

About 250 of the calls that are not offered are `float32`. Most others are complex numbers, or functions that the recorder could not name.

The usual tolerance is wider for a few functions, because scipy has fewer digits there: `dunnett` (5e-4, its points are random), `ansari` (3e-7) and `fisher_exact` (1e-8). The powers of Box-Cox and Yeo-Johnson agree to 1e-6, as far as a search for the top of a flat curve can tell. 1,767 calls are kept as a test in [`stats_test_check`](../stats_test_check).

## Speed

Milliseconds for samples of this many numbers, the best of several, one core, Apple Silicon. Measured with [`stats_test_bench`](../stats_test_bench).

| | 100 | scipy | 10,000 | scipy | 100,000 | scipy |
| --- | --- | --- | --- | --- | --- | --- |
| `describe` | 0.002 | 0.58 | 0.18 | 1.1 | 1.8 | 6.0 |
| `rankdata` | 0.003 | 0.05 | 0.81 | 1.3 | 14 | 17 |
| `ttest_ind` | 0.002 | 0.45 | 0.09 | 0.58 | 1.0 | 1.4 |
| `f_oneway` | 0.002 | 0.29 | 0.21 | 0.49 | 5.2 | 2.3 |
| `mannwhitneyu` | 0.015 | 0.34 | 4.4 | 3.5 | 80 | 43 |
| `kendalltau` | 0.011 | 0.20 | 4.8 | 2.9 | 82 | 38 |
| `ks_2samp` | 0.009 | 0.41 | 1.1 | 5.3 | 12 | 44 |
| `pearsonr` | 0.002 | 0.16 | 0.17 | 0.31 | 1.7 | 1.2 |

Of the 55 functions measured none takes more than 2.3 times as long as scipy's at any size.
