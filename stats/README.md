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
- `irwinhall.fit`, `pearson3.fit` by moments, `truncnorm` with censored data and `poisson_binom.rvs` run, where scipy raises an error.

## Not here

- `float32`, `longdouble`, complex numbers, masked arrays, array API backends, deprecated names and plotting.
- Subclasses of `rv_continuous`. A distribution of your own implements the trait `Distribution` of [README_more.md](README_more.md).
- The `dni` and `fft` methods of `levy_stable`.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the methods. The own cases ask every method of every distribution, with at least 6 sets of parameters, in the body, far in both tails, at the ends and past them. Small chances are compared by their own size.

| | Calls | Same | scipy is wrong | Not offered | Different |
| --- | --- | --- | --- | --- | --- |
| scipy's tests | 20,722 | 20,572 | 150 | 0 | 0 |
| Own cases | 27,461 | 26,749 | 712 | 0 | 0 |

An answer counts as scipy's error only when a second way of computing it agrees with this package. Most of them are:

- `levy_stable` (84): the far tail is lost, and places near the middle are moved into it.
- `nchypergeom_wallenius` and `nchypergeom_fisher` (92): chances below 1e-10 are left out.
- `geninvgauss`, `norminvgauss` and `studentized_range` (118): the tail is an integral with an absolute error.
- `pareto`, `f`, `ncf`, `yulesimon`: moments that do not exist come out as numbers.
- `bradford` and `poisson`: moments out of a formula that cancels, or out of a sum that stops after 1000 terms.
- `hypergeom`, `logser`, `yulesimon`: nan, or a cdf without steps, between two whole numbers.
- Quantiles far in a tail, which scipy finds only to an absolute error of 1e-14.

The recorder left out calls that raise an error, arrays of parameters in `rvs`, calls of `expect` with a function that it could not write down, fits with all parameters fixed or with an optimizer as a function, subclasses, and the `fft` method.

The tolerance is 1e-9. It is wider where scipy has fewer digits:

| | |
| --- | --- |
| `cdf` or `sf` that scipy takes as 1 minus the other | 16 roundings of 1; 64 for `argus`, 5e-13 for `truncnorm`, 1e-12 for `betabinom`, `betanbinom`, `nhypergeom`, `skewnorm`, 1e-11 for `gausshyper` |
| Skewness and kurtosis out of moments about 0 | rounding, times (mean / std)³ or ⁴ |
| Moments, entropies and `expect` that are integrals | 1.5e-8; 1e-6 for `kappa4`, `ncf`, `crystalball`, `exponweib`, `gibrat`, `burr12`, `lognorm`; 1e-5 for `genhyperbolic`, `norminvgauss`; 1e-4 for `dweibull` with an infinite density; 1e-3 for `johnsonsu` |
| `kstwo.pdf`, a quotient of differences | 1e-7 |
| `studentized_range` | 1e-7, or 1e-11 absolute |
| `skewnorm`, a tail below 1e-6 | 1e-3 |
| `beta.ppf` with parameters from 1e8 | 1e-8 |
| Chances of `nchypergeom_fisher` and `nchypergeom_wallenius` | 1e-7 |
| Fits by a search | the likelihood to 1e-3; `stats.fit` to 1e-6 |

4,328 of the calls are kept as tests in [`stats_dist_check`](../stats_dist_check).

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

Of the 882 pairs measured two take more than three times as long as scipy's, both at 10,000 numbers: `weibull_min.cdf` (0.68 against 0.18) and `weibull_min.sf` (0.56 against 0.17).
