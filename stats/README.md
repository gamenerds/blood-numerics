# stats

Distributions, tests and estimates, as `scipy.stats` has them. This page is about the distributions of one variable. [README_test.md](README_test.md) has the summaries and hypothesis tests, [README_more.md](README_more.md) the distributions of many variables, even points and samplers.

```blood
let wait = stats.gamma(2.5).scaled(0.0, 3.0)
let (early, late) = (wait.cdf(2.0), wait.sf(60.0))      // 0.0685, 1.49e-7
let (low, high) = wait.interval(0.95)                    // 1.247 to 19.249
let hits = stats.binom(10.0, 0.3)
let three = hits.pmf(3.0)                                // 0.2668
let g = nprand.default_rng(7)
let sample = wait.rvs(500, mut g)
let fitted = stats.Family.Gamma.fit(sample, stats.Fit { floc: .Some(0.0) })?   // shape 2.557, scale 2.696
let shapes: Vec<stats.Continuous> = [stats.norm(), stats.t(4.0), stats.levy_stable(1.7, 0.3)]
let tails = shapes.map({ d => d.sf(6.0) })               // 9.87e-10, 0.00194, 0.00933
```

All 110 continuous and 21 discrete distributions of scipy are there, under its names and with its order of parameters. A distribution is a plain value, `Continuous` or `Discrete`, that can be kept in a list and passed on. `scaled(loc, scale)` and `moved(loc)` put it in its place.

| | |
| --- | --- |
| At a place | `pdf`, `logpdf` or `pmf`, `logpmf`; `cdf`, `logcdf`, `sf`, `logsf` |
| At a chance | `ppf`, `isf`, `interval` |
| Of the whole | `mean`, `var`, `std`, `skew`, `kurtosis`, `stats`, `median`, `entropy`, `moment`, `support`, `expect` |
| Random values | `rvs(n, mut g)` with a `Generator` or a `RandomState` of [`nprand`](../nprand) |
| From data | `Family.Gamma.fit(data, Fit { .. })`, `fit_loc_scale`, `nnlf`, `fit_censored` with `CensoredData`, `stats.fit` within bounds |
| From a table | `rv_histogram`, `rv_discrete` |
| By name | `stats.continuous("gamma", [2.5])`, `stats.discrete("binom", [10.0, 0.3])` |

## What differs

- A method takes one number and gives one: `a.map({ x => d.cdf(x) })` for many. Parameters are single numbers too.
- Parameters that are not allowed give nan in every answer. For `rvs` and `fit` they are a mistake of the caller.
- `rvs` needs a generator. With the same seed the numbers are those of scipy.
- `fit` belongs to the family. The first shapes are fixed with `f0` to `f3`, and the search is one of four, `optimizer: .Powell`, not a function of your own. Data that cannot be fitted fail with a `FitError`.
- `levy_stable(alpha, beta, .S0)` chooses the parameterization, and there is one way to compute it, the integral of Nolan. With `alpha` 1 the scale moves all methods alike.
- `expect` takes `Expect { lb, ub, conditional, epsrel, limit }`. The error it aims at is 1e-12 of the mean. It is nan where the density has no digits left, such as `gamma(1e15)`, whose logarithm is a difference of numbers near 1e16. The other options of `quad`, and `maxcount`, `tolerance` and `chunksize` of the discrete distributions, are not there.
- `expect` of a function that itself leaves the range of `f64` where the distribution still has weight, such as x^5 of `lognorm(6)`, is `inf`. `moment` has the formula.
- A mean or moment without an end is `inf` or `-inf`, and one that does not exist is nan. For most of these scipy has a finite number or nan.
- `irwinhall.fit` and the conditional `expect` of `poisson_binom` run, where scipy raises an error. So does `truncnorm.fit_censored` where scipy runs out of stack, but the end of that search can leave data outside of the support.

## Not here

- `float32`, `longdouble`, complex numbers, masked arrays, array API backends, deprecated names and plotting.
- Subclasses of `rv_continuous`. A distribution of your own implements the trait `Distribution` of [README_more.md](README_more.md).
- The `dni` and `fft` methods of `levy_stable`.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the methods. The own cases ask every method of every distribution, with at least 6 sets of parameters, in the body, far in both tails, at the ends and past them, and the mean and the moments up to the fifth also for extreme shapes. Small chances are compared by their own size.

| | Calls | Same | Differs, judged for this package | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| scipy's tests | 20,722 | 20,475 | 247 | 0 | 0 |
| Own cases | 33,493 | 30,770 | 2,723 | 0 | 0 |

A call that differs is judged for this package only when a second way of computing it agrees with this package: an integral over the chances, over the density in other steps or over the steps of the cdf, a series, a sum by ratios, or a formula. Where both are wrong the check fails. The second ways of means and moments were themselves compared with [mpmath](https://mpmath.org), and 416 of its numbers, of 120 distributions, are kept as a test of the package and of them.

Four kinds of answer are judged with the package's own functions:

- A quantile by the cdf there and at the numbers next to it.
- A fit by the likelihood of the data, or by the moments that it should have.
- `hypergeom`, `logser` and `yulesimon` between two whole numbers by the answer at the lower one.
- `logsf` of a discrete distribution where scipy has nan, by the logarithm of `sf`.

A difference is not always a mistake of scipy. The 2,970 calls are of these kinds, each call by its largest difference:

| | Calls |
| --- | --- |
| Infinity here and nan in scipy, mostly for moments without an end: a matter of convention | 637 |
| nan here for a moment that does not exist, a number or infinity in scipy | 81 |
| Less than 1e-6 of the value: a matter of precision | 417 |
| 1e-6 to 1e-2 of the value | 337 |
| More than 1e-2 of the value | 756 |
| A number on one side, and infinity, or for scipy nan, on the other | 685 |
| Infinity with the other sign | 42 |
| Fits and draws | 15 |

Most are from cases at extreme parameters, many ask the same thing several times, and no one outside of this project has checked them yet. By method:

| | Calls | |
| --- | --- | --- |
| `moment`, `expect` | 1,690 | Numbers or nan for moments without an end; an infinite density or a heavy tail that `quad` misses; `rv_histogram`; sums that stop after 1000 terms |
| `mean`, `var`, `skew`, `kurtosis` | 210 | Formulas that cancel, `kstwo` and `ksone`, moments without an end |
| `entropy` | 43 | The same integrals and sums |
| `ppf`, `isf` | 400 | Found to an absolute error of 1e-14; `isf(q)` as `ppf(1 - q)` |
| `pdf`, `cdf`, `sf` and their logarithms | 605 | `levy_stable`, `tukeylambda`, `nchypergeom_wallenius`, `kstwo` from 141 numbers on, `geninvgauss`, `norminvgauss`: tails with an absolute error, or an approximation |
| `fit`, `nnlf`, `rvs` | 22 | They follow from the ones above |

The recorder left out calls that raise an error, arrays of parameters in `rvs`, calls of `expect` with a function that it could not write down, fits with all parameters fixed or with an optimizer as a function, subclasses, and the `fft` method.

The tolerance is 1e-9, or 1e-8 between this package and the second way of a mean, a moment or an entropy. It is wider here:

| | |
| --- | --- |
| `cdf` or `sf` that is 1 minus the other | 16 roundings of 1; 64 for `argus`, 5e-13 for `truncnorm`, 1e-12 for `betabinom`, `betanbinom`, `nhypergeom`, 1e-11 for `gausshyper` |
| Means and moments whose parts cancel | 1e-11 of the mean of the absolute value |
| Skewness and kurtosis out of moments about 0 | the same, times (mean / std)³ or ⁴ |
| `kstwo.pdf`, in scipy a quotient of differences | 1e-7 |
| `kstwo.sf` for more than 1000 numbers, where both sides count | 1e-9 + 0.05 / n², absolute |
| `studentized_range` | 1e-11, absolute |
| `beta.ppf` with parameters from 1e8 | 1e-8 |
| Gamma functions with a parameter from 1e5 on, where they differ | 1e-6 |
| Chances of `nchypergeom_fisher` and `nchypergeom_wallenius`, where they differ | 1e-7 |
| Fits by a search | the likelihood to 1e-3; `stats.fit` to 1e-6 |

4,349 of the calls are kept as tests in [`stats_dist_check`](../stats_dist_check).

Known to be less exact:

- Where a small `cdf` or `sf` is 1 minus the other, as in scipy, it has the rounding of 1 in it, and below 1e-16 it is 0: `argus`, `foldcauchy`, `foldnorm`, `loguniform`, `rel_breitwigner`, `truncnorm`, `truncpareto`, `vonmises`.
- `expect` of a function that differs from 0 only on a short stretch, or that has thousands of waves, can miss it: most stretches of a fiftieth of the standard deviation are not seen, and the answer is then 0 or a part of the right one. Give such a stretch as `lb` and `ub`.
- `expect` of a function that leaves the range of `f64` just outside of the weight lacks what lies there: `lognorm(25).expect(x)` is 6e-4 too large.
- Skewness and kurtosis out of moments lose digits where the standard deviation is small beside the mean. The families that become narrow with a large parameter have a series for it; the others, such as `exponweib`, do not.
- `pareto(b).cdf` for `b` below 1e-6 and `exponweib.sf` near 1 have the rounding of 1 in them.
- A chance can be one rounding above 1: `irwinhall`, `kappa3`.
- `boltzmann.var`, `skew` and `kurtosis` are scipy's formulas, which cancel for small `lambda`. `moment` is exact.
- `tukeylambda.mean()` is 0 also for `lambda` of -1 and below, as in scipy, where the mean does not exist. `moment(1)` is nan.
- `kstwo` for more than 1000 numbers is an approximation, as in scipy.

## Speed

Milliseconds for this many numbers, the best of several, one core, Apple Silicon. Measured with [`stats_dist_bench`](../stats_dist_bench).

| | 100 | scipy | 10,000 | scipy |
| --- | --- | --- | --- | --- |
| `norm.pdf` | 0.0015 | 0.025 | 0.16 | 0.17 |
| `norm.cdf` | 0.002 | 0.019 | 0.20 | 0.16 |
| `norm.ppf` | 0.002 | 0.034 | 0.19 | 0.23 |
| `norm.rvs` | < 0.001 | 0.018 | 0.051 | 0.083 |
| `gamma.cdf` | 0.010 | 0.026 | 0.99 | 0.67 |
| `gamma.ppf` | 0.040 | 0.059 | 4.1 | 3.2 |
| `beta.cdf` | 0.005 | 0.024 | 0.46 | 0.27 |
| `t.cdf` | 0.018 | 0.040 | 1.8 | 1.5 |
| `nct.cdf` | 0.038 | 0.076 | 3.7 | 4.1 |
| `norminvgauss.cdf` | 0.007 | 0.12 | 0.60 | 10.5 |
| `kstwo.ppf` | 0.20 | 0.35 | 35 | 153 |
| `binom.pmf` | 0.009 | 0.040 | 0.91 | 0.79 |
| `binom.cdf` | 0.006 | 0.045 | 0.62 | 0.82 |
| `poisson.ppf` | 0.085 | 0.20 | 9.3 | 16 |
| `gamma`, `fit` | 0.097 | 2.4 | 7.6 | 20 |
| `t`, `fit` | 0.54 | 33 | 31 | 186 |
| `beta`, `fit` | 0.33 | 5.9 | 26 | 40 |

| | 1 | scipy | 100 | scipy |
| --- | --- | --- | --- | --- |
| `levy_stable.pdf` | 0.055 | 0.45 | 5.0 | 43 |
| `levy_stable.cdf` | 0.045 | 0.16 | 4.6 | 9.4 |
| `studentized_range.cdf` | 0.17 | 2.9 | 17 | 276 |
| `studentized_range.ppf` | 1.9 | 33 | 206 | 3405 |

Of the 884 pairs measured 15 take more than three times as long as scipy's, all at 10,000 numbers and none more than 4.2 times: `weibull_min`, `johnsonsu`, `lognorm`, `genextreme`, `invgauss`, `poisson.pmf` and `f.isf`.

`expect` and `moment` took a hundredth of scipy's time in the middle of 124 distributions, most of them 0.01 to 0.1 ms. `zipf`, `nbinom`, `yulesimon` and `betanbinom` take up to 5 times as long as scipy, which ends the sum early, and moments without an end up to 15 times: 0.2 ms for `cauchy`. `kstwo` takes 20 to 180 ms with 1000 numbers, and 0.6 s with 20,000.
