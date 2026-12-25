# Many variables, even points, samplers and distributions as values

Distributions of vectors, matrices and tables, density estimates, `scipy.stats.qmc`, `scipy.stats.sampling`, Sobol' indices, censored samples, and the new distributions of `scipy.stats` with their arithmetic. The code is in the files that start with `multi_`, `kde_`, `qmc`, `sampling_` and `more_`.

```blood
let g = nprand.default_rng(7)
// two numbers that go together, and the chance that both are below 1
let cov = stats.Covariance.from_matrix(nd.of([2, 2], [1.0, 0.5, 0.5, 2.0]))?
let pair = stats.multivariate_normal([0.0, 0.0], cov)
let points = pair.rvs([500], mut g)?
let both = pair.cdf(nd.list([1.0, 1.0]), mut g).data[0]
// the density they seem to come from
let kde = stats.gaussian_kde.new(points.transpose([1, 0]))?
let middle = kde.pdf(nd.of([2, 1], [0.0, 0.0])).data[0]
// the smallest of five waiting times, cut off at 3
let wait = stats.truncate(stats.exp(stats.Normal(0.0, 0.5)), 0.0, 3.0)
let first = stats.order_statistic(wait, 1.0, 5.0)
let (mean, early) = (first.mean(.None), first.cdf(0.5, .None))
// 1024 points that fill a square evenly
let square = stats.Sobol.new(2, nprand.SeedSequence.of(7))
let gap = stats.discrepancy(square.random_base2(10)?)
// draws from a density that is known up to a factor
let table = stats.NumericalInversePolynomial.new({ x => std.f64.exp(-x * x * x * x) })?
let draws = table.rvs(1000, mut g)
```

Here `both` is 0.6697, `middle` is 0.1302, `mean` is 0.5871, `early` is 0.3551 and `gap` is 7.7e-7.

## What differs

Many variables:

- A distribution is made once, `stats.dirichlet([1.0, 2.0])`, and has the methods. The covariance is always a `Covariance`; `Covariance.from_matrix` takes a matrix and `allow_singular`. The fits are `multivariate_normal_fit` and `vonmises_fisher_fit`.
- Answers keep dimensions of one element. The points of `dirichlet` lie along the last dimension, the matrices of `wishart` in the last two.
- `logcdf` of a box with a negative sign is nan. A cdf in three dimensions and more is an estimate that is as exact as scipy's, but not the same digits.
- `multinomial` and `multivariate_hypergeom` draw from a `Generator` only. The signs in `ortho_group` and its kin are scipy's up to 25 dimensions, and beyond that random in the same way.
- The bandwidth of `gaussian_kde` by a function of your own is `.Factor(x)` with its value.

Even points:

- An engine takes a `SeedSequence`: `seed=7` of scipy is `nprand.SeedSequence.of(7)`, and `rng=7` is a `.child()` of it. `qmc_integers` does the work of the method `integers`.
- `sobol_indices` gives a table with a row for each output and a column for each input. `sobol_indices_of` takes the values of the function, and `f_a`, `f_b` and `f_ab` in the result are there for an estimator of your own.

Samplers:

- A set-up takes closures and builds a table. `SimpleRatioUniforms`, `RatioUniforms` and `TransformedDensityRejection` take the density again when they draw. The logarithm of a density is passed as `{ x => std.f64.exp(logpdf(x)) }`.
- `NumericalInverseHermite` has a constructor for each order: `linear`, `cubic` and `quintic`. `qrvs` maps points that are already drawn.
- `FastGeneratorInversion` has right answers where scipy applies loc and scale twice.

Distributions as values:

- `Normal`, `make_distribution(stats.gamma(2.0))` and the rest are a `RandomVariable`. Each has one set of parameters, no arrays of them. Arithmetic is `x.times(2.0).plus(1.0)`, `x.power(3)`, `x.from(c)` for c - x, `x.under(c)` for c / x and `x.raised(c)` for c^x.
- Every method ends with the way to find the answer, `.None` for the best one: `x.cdf(1.0, .Some(.Quadrature))`. Of a named way nothing is remembered, so `.Transform` and `.Normalize` find the moments that they need.
- The functions of two places are `cdf2`, `ccdf2`, `logcdf2` and `logccdf2`. The kurtosis of a normal is 3.
- A distribution of your own implements the trait `Distribution`: a support and one formula are enough for all methods. Such a type cannot be transformed or mixed. A discrete one of the old distributions is made with `make_discrete_distribution`.
- `sample` takes a `Generator`. For even points give them to `icdf`.

What to know:

- A wrong argument ends the program: points outside the unit cube, `order_statistic` of a place that is not whole, weights of a `Mixture` that do not add up to 1, a named way that a distribution does not have. A nan among the parameters gives nan.
- `rvs` of `SimpleRatioUniforms` and `RatioUniforms` fails when 50,000 attempts bring nothing; scipy's `SimpleRatioUniforms` goes on for ever.
- Some answers of scipy are wrong for extreme parameters, and the port has the same: `vonmises_fisher` in hundreds of dimensions with a small `kappa` has an infinite density, `multivariate_normal.cdf` in two dimensions is 0 below about 1e-17, and `truncate` far out in a tail and `exp` of a wide normal lose their digits.
- The entropy of a `Mixture` whose parts lie apart is right to about three digits only.

## Not here

- `float32`, `longdouble`, array API backends, printing and plotting.
- `releps` of the cdf of many variables, which scipy takes and does not use.
- `cache_policy`, `validation_policy` and `reset_cache`: nothing is kept, and wrong parameters give nan.
- `multivariate_hypergeom` without any kind of thing.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions. More cases cover each function with at least 10 calls and each option: edges, nan, infinities, singular matrices, both kinds of generator, every way of the new distributions.

| | Calls | Same | Differs, judged for this package | No seed | Not offered | Different |
| --- | --- | --- | --- | --- | --- | --- |
| scipy's tests | 12,894 | 12,610 | 1 | 153 | 130 | 0 |
| Own cases | 12,463 | 12,312 | 151 | 0 | 0 | 0 |

"No seed" are draws from a generator that the test did not seed. Of the calls that are not offered 71 are classes of the tests within a transformation, 30 are draws with arrays of parameters, and 9 are private ways.

In scipy's tests the one call is decided by rounding: `TransformedDensityRejection` of a density below 1e-200 at its first points. In the own cases:

- `random_table.rvs` with one row or one column has counts below 0 (16), and `Sobol` with one or two bits leaves columns without direction numbers (2).
- `tol` of a new distribution is not taken as a logarithm in the quadratures of logarithms (18).
- A `Mixture` ends its quantiles at a finite number or nan (48), moments of `abs(X)` are integrated over a jump (36), nan gives a number (20), and the cdf of `invgauss` and `skellam` is nan at infinity (11).

These functions are compared with a wider tolerance than 1e-9:

| | Tolerance | Why |
| --- | --- | --- |
| cdf of a normal in three dimensions and more, `integrate_box` | 4e-5, 4e-4 with few places | random shifts, three standard errors |
| `logcdf` of the same, cdf of `multivariate_t` | 1e-4, 5e-4 | the same |
| draws with a singular covariance | 1e-7 | the root of a rounded 0 |
| `mode` | 1e-7 | flat at the top |
| `lmoment` of a truncated variable | 5e-9 | cancellation far in a tail, in both |
| moments that are 0 by symmetry | 1e-13 to 1e-9 of the size of the sum | cancellation |
| `Mixture.icdf` | 1e-12, absolute | cancellation |
| `FastGeneratorInversion.qrvs`, and draws of three densities by `NumericalInversePolynomial` | 1e-8, absolute | the table's own accuracy |
| `ppf` of a sampler near 0 and 1; of `1 / cosh(x)` | 1e-5; 5e-9 | the density is small there |
| `ppf_hat` | 5e-11, absolute | cancellation |
| draws of `SimpleRatioUniforms` without a mode | 1e-6, absolute | the mode is searched for |
| `evaluate_error` | 1e-13 to 2e-8; 5% for `beta` | an error is a difference of near numbers |

1,706 calls are kept as a test in [`stats_more_check`](../stats_more_check).

## Speed

Milliseconds, the best of several, one core, Apple Silicon: Blood and scipy at a small, a middle and a large size.

| | Small | scipy | Middle | scipy | Large | scipy |
| --- | --- | --- | --- | --- | --- | --- |
| `multivariate_normal.logpdf`, 3 numbers: 10, 1,000, 100,000 points | < 0.001 | 0.0055 | 0.015 | 0.027 | 1.3 | 1.7 |
| `multivariate_normal.rvs`, the same | 0.001 | 0.021 | 0.03 | 0.049 | 2.9 | 2.1 |
| `multivariate_normal.cdf`, 5 numbers: 1, 10, 50 points | 1.1 | 0.76 | 12 | 8.2 | 61 | 43 |
| `wishart.rvs`, 4 × 4: 10, 1,000, 10,000 | 0.0016 | 0.025 | 0.17 | 0.86 | 1.7 | 8.5 |
| `multinomial.rvs`: 10, 1,000, 10,000 | 0.0034 | 0.0039 | 0.36 | 0.29 | 3.4 | 2.9 |
| `ortho_group.rvs`: 3, 10, 100 dimensions | < 0.001 | 0.0085 | 0.0026 | 0.01 | 0.39 | 0.26 |
| `gaussian_kde.pdf`, 100 places: 50, 500, 5,000 numbers | 0.019 | 0.026 | 0.19 | 0.13 | 1.9 | 1.3 |
| `ecdf`: 10, 1,000, 100,000 | < 0.001 | 0.042 | 0.017 | 0.093 | 7.9 | 9.6 |
| `logrank`: the same | < 0.001 | 0.11 | 0.056 | 0.29 | 25 | 32 |
| `Sobol`, 10 columns: 16, 1,024, 65,536 | 0.02 | 0.19 | 0.033 | 0.2 | 0.91 | 1.2 |
| `Halton`: the same | 0.011 | 0.14 | 0.23 | 0.33 | 15 | 13 |
| `LatinHypercube`: the same | < 0.001 | 0.037 | 0.058 | 0.12 | 5.7 | 7.4 |
| `PoissonDisk.fill_space`: radius 0.1, 0.033, 0.01 | 0.2 | 12 | 2.1 | 115 | 26 | 1308 |
| `discrepancy`, 5 columns: 16, 256, 2,048 | 0.001 | 0.0022 | 0.25 | 0.2 | 17 | 13 |
| `NumericalInversePolynomial.rvs`: 10, 1,000, 100,000 | < 0.001 | 0.0019 | 0.0076 | 0.011 | 0.87 | 0.99 |
| `TransformedDensityRejection.rvs`: the same | < 0.001 | 0.0018 | 0.0083 | 0.012 | 0.96 | 1.3 |
| `SimpleRatioUniforms.rvs`: the same | < 0.001 | 0.0035 | 0.065 | 0.39 | 6.7 | 44 |
| `DiscreteAliasUrn.rvs`: the same | < 0.001 | 0.0018 | 0.0078 | 0.012 | 1 | 1.2 |
| `Normal.pdf`: 1, 1,000, 100,000 | < 0.001 | 0.0065 | 0.013 | 0.011 | 1.5 | 0.5 |
| `Normal.cdf`: the same | < 0.001 | 0.0063 | 0.013 | 0.013 | 1.4 | 0.77 |
| `cdf` of a truncated normal by quadrature: 1, 100, 1,000 | 0.0039 | 0.3 | 0.39 | 0.49 | 3.7 | 1.6 |
| `Mixture.icdf`: 1, 100, 1,000 | < 0.001 | 0.68 | 0.07 | 1.2 | 0.69 | 2.2 |

| | Blood | scipy |
| --- | --- | --- |
| `NumericalInversePolynomial`, set-up | 0.072 | 0.69 |
| `NumericalInverseHermite`, set-up | 0.21 | 1.4 |
| `TransformedDensityRejection`, set-up | 0.0072 | 0.028 |
| `FastGeneratorInversion`, set-up | 0.19 | 1.9 |
| `lmoment` of a gamma distribution | 0.083 | 0.73 |
| `mean` of an order statistic | 0.045 | 0.69 |
| `entropy` of a truncated normal | 0.0085 | 0.4 |
| `mode` of a truncated normal | < 0.001 | 0.7 |

`Normal.pdf` of 100,000 numbers takes three times as long as scipy, since each number is asked for by itself.
