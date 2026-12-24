# special

The gamma, beta and error functions, the functions behind the usual distributions, and small helpers such as `logsumexp`, as `scipy.special` has them. Works on numbers, and on [`nd`](../nd) arrays where a function needs a whole array.

```blood
let g = special.gamma(4.5)                                                     // 11.6317...
let p = nd.list([0.05f64, 0.5, 0.95]).map { x => special.gammaincinv(2.0, x) }
let w = special.wofz(fourier.Complex { re: 1.0, im: 2.0 })
let total = special.logsumexp(scores, special.LogSum { axes: .Some([1]) })
let f = special.fresnel(1.0)                                                   // f.s and f.c
```

What is here, 140 names of scipy's list:

- gamma, its logarithm, inverse and derivatives, incomplete gamma and beta with their inverses, `zeta`, Bernoulli and Euler numbers
- `erf` and its relatives, Fresnel integrals, `wofz`, `voigt_profile`, `owens_t`
- the chances, quantiles and parameters of the binomial, negative binomial, Poisson, normal, chi square, F, t, gamma, Kolmogorov and Smirnov distributions, and of the noncentral ones
- binomial coefficients, permutations, factorials, Stirling numbers
- powers and logarithms near 1, entropies, `boxcox`, sines of degrees, `softmax`

96 more functions: the ones that `scipy.stats` calls in private (`binom_pmf`, `hypergeom_cdf`, `landau_ppf`, `skewnorm_ppf`, `nct_sf` and so on), and the versions for complex numbers and for exact whole numbers.

## What differs from scipy

- A function takes and gives one `f64`. For an array, `a.map { x => special.erf(x) }`.
- Complex numbers have functions of their own: `gamma_complex`, `erf_complex`, `logsumexp_complex`.
- `comb_exact`, `perm_exact`, `factorial_exact` and `stirling2_exact` give an `i64`, and none if the number is 2^63 or more. scipy goes on with Python's long integers.
- `logsumexp` with `return_sign` is `logsumexp_signed`.
- No warnings and no `errstate`: an argument outside the domain gives `nan`, a result that is too large `inf`.
- `float32`, `out=`, `where=` and `dtype=` are out.
- Far tails of the noncentral distributions keep their digits. scipy's are often 0, `nan` or a wrong number there.
- Quantiles of the noncentral distributions are not certain for chances below 1e-290.

## How it was checked

scipy 1.18.1's own tests ran with a recorder around the functions, and all functions got more cases, many at the edges of their domains. All the calls were made again here:

| | Calls | Same answer | scipy's own answer is wrong or left open | Not offered here | Different |
| --- | --- | --- | --- | --- | --- |
| From scipy's tests | 5,515 | 5,474 | 28 | 13 | 0 |
| Cases of our own | 7,184 | 6,654 | 530 | 0 | 0 |

- One call often holds many numbers. "Same" means each to 9 digits, or to 1e-12 of the largest one in the call.
- Two exceptions. Numbers below 1e-307 have fewer digits, so two such numbers count as the same. Complex `fresnel` next to one of its zeros may be off by 1e-14.
- The 558 calls in the third column, each under one reason: 306 were settled by values worked out with mpmath to 40 digits or more. They are in [`special_check/exact.txt`](../special_check/exact.txt).
- In 164 more the function was asked for an argument or a parameter, and scipy's answer does not lead back to the chance. Ours does, or is the end of the range where none does.
- In 41 no parameter fits at all, and scipy and this package name different ends of the range.
- The other 47 are plain: `powm1(1e-300, -2)` is 0 in scipy, `sinc(1)` is not, and the sine of an infinite angle is 0.
- The most common cases are the inverse Gauss quantiles, noncentral F with a noncentrality of 0, and the parameters of noncentral F and t.
- The 13 calls not offered ask for `float32`, or for `out=`.

1,665 of the calls are kept as tests in [`special_check`](../special_check).

## Speed

Nanoseconds for each number, in an array of 100,000, the best of several runs, one core, Apple Silicon.

| | Blood | scipy |
| --- | --- | --- |
| `gamma` | 12.1 | 9.5 |
| `gammaln` | 6.6 | 5.3 |
| `erf` | 6.6 | 6.3 |
| `erfcx` | 3.0 | 4.0 |
| `ndtri` | 7.6 | 6.0 |
| `gammainc` | 82 | 66 |
| `betainc` | 167 | 147 |
| `betaincinv` | 493 | 398 |
| `stdtrit` | 260 | 153 |
| `ncfdtr` | 409 | 352 |
| `nctdtr` | 1,514 | 418 |
| `owens_t` | 93 | 46 |
| `smirnov` | 4,920 | 7,440 |
| `wofz`, complex | 49 | 39 |
| `gamma`, complex | 97 | 76 |
| `logsumexp` | 4.6 | 7.0 |
| `softmax` | 5.3 | 3.3 |

`nctdtr` is 3.6 times slower. It sums and integrates only positive terms, which takes more of them, so that small chances keep their digits.

## What is not here

- `errstate`, `geterr`, `seterr`, `SpecialFunctionWarning` and `SpecialFunctionError`
- Bessel, Airy, elliptic, hypergeometric, Legendre, Mathieu, spheroidal, Struve, Kelvin and parabolic cylinder functions, orthogonal polynomials, Lambert W, and the exponential, sine and logarithmic integrals

The code follows scipy, and with it Cephes, Boost.Math and the Faddeeva package. Their licences are in [`LICENSE`](LICENSE).
