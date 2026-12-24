# special

The functions of `scipy.special`: gamma, beta and error functions, the functions behind the usual distributions, Bessel, elliptic, hypergeometric, Legendre and Mathieu functions, orthogonal polynomials, and small helpers such as `logsumexp`. They work on numbers, and on [`nd`](../nd) arrays where a function needs a whole array.

```blood
let g = special.gamma(4.5)                                                     // 11.6317...
let p = nd.list([0.05f64, 0.5, 0.95]).map { x => special.gammaincinv(2.0, x) }
let w = special.wofz(fourier.Complex { re: 1.0, im: 2.0 })
let total = special.logsumexp(scores, special.LogSum { axes: .Some([1]) })
let f = special.fresnel(1.0)                                                   // f.s and f.c
let ripple = special.jv(2.5, 1.0)
let radii = special.jn_zeros(0, 3)
let rule = special.roots_legendre(5)
let area = 0.0f64
for i in 0..5 { area += rule.w[i] * std.f64.exp(rule.x[i]) }
let p3 = special.legendre(3)
let y21 = special.sph_harm_y(2, 1, 0.5, 0.3)
let root = special.lambertw(fourier.Complex { re: 1.0, im: 0.0 })
let period = 4.0 * special.ellipk(0.25)
```

`area` is the integral of e^x from -1 to 1, and `p3.eval(0.5)` is -0.4375.

What is here, 339 functions of scipy's list:

- gamma, its logarithm, inverse and derivatives, incomplete gamma and beta with their inverses, `zeta`, Bernoulli and Euler numbers
- `erf` and its relatives, Fresnel integrals, `wofz`, `voigt_profile`, `owens_t`
- the chances, quantiles and parameters of the binomial, negative binomial, Poisson, normal, chi square, F, t, gamma, Kolmogorov and Smirnov distributions, and of the noncentral ones
- binomial coefficients, permutations, factorials, Stirling numbers
- powers and logarithms near 1, entropies, `boxcox`, sines of degrees, `softmax`
- Bessel, Airy, Kelvin and Struve functions with their zeros, `wright_bessel`
- hypergeometric functions, elliptic integrals and functions, exponential, sine and logarithmic integrals, Lambert's W
- orthogonal polynomials with their roots and weights, Legendre functions and spherical harmonics
- Mathieu, spheroidal and parabolic cylinder functions

96 more functions: the ones that `scipy.stats` calls in private (`binom_pmf`, `hypergeom_cdf`, `landau_ppf`, `skewnorm_ppf`, `nct_sf` and so on), and the versions for complex numbers and for exact whole numbers.

## What differs from scipy

- A function takes and gives one `f64`. For an array, `a.map { x => special.erf(x) }`.
- Complex numbers have functions of their own: `gamma_complex`, `jv_complex`, `hyp2f1_complex`.
- `comb_exact`, `perm_exact`, `factorial_exact` and `stirling2_exact` give an `i64`, and none if the number is 2^63 or more. scipy goes on with Python's long integers.
- `logsumexp` with `return_sign` is `logsumexp_signed`.
- No warnings and no `errstate`: an argument outside the domain gives `nan`, a result that is too large `inf`.
- `float32`, `out=`, `where=` and `dtype=` are out.
- Far tails of the noncentral distributions keep their digits. scipy's are often 0, `nan` or a wrong number there.
- Quantiles of the noncentral distributions are not certain for chances below 1e-290.
- The `_all` functions take arrays.
- The Hankel functions and `lambertw` are complex only.
- Several answers are a struct with scipy's names: `airy(x).bip`, `ellipj(u, m).sn`, `jnyn_zeros(n, nt).ynp`. A function and its derivative are `Slope { y, yp }`, a row of both `Slopes`.
- `jacobi`, `legendre` and the others give an `OrthoPoly` with `coeffs`, `roots`, `weights`, `eval` and `weight_func`. The coefficients come from the recurrence and not from products over the roots, which is more exact. The `roots_` functions always give `mu`, the sum of the weights.
- `legendre_p` and its kin give the value and `diff_n` derivatives in a list. `sph_harm_y` with derivatives is `sph_harm_y_diff`, and `sph_harm_y_all_diff` for a table. `legendre_p` is real.
- Poles of `lqn` and `lqmn` are infinite, where scipy writes 1e300. What `riccati_jn` and `riccati_yn` do not reach is nan, where scipy returns memory that nobody wrote.
- `n = 0` in a `roots_` function, `nt = 0` zeros and a parameter outside the family's range are mistakes of the caller and stop the program. Arguments outside the domain of a function give nan.

In these places scipy is wrong and this package is not:

- `pro_rad2`, `obl_rad2` and the modified Mathieu functions of high order. The check is their Wronskian.
- `hyp2f1` for parameters beyond about 15. Of 600 random calls with parameters up to 40, scipy was off by more than 1e-9 in 121 and this package in 5. Up to 80 it was 92 and 12 of 300. The truth was worked out with 400 digits. `hyp2f1_complex` is as good for a real argument below 1. For complex arguments it is only a little better than scipy's: of 300 random calls with parameters up to 40, scipy was off in 51 and this package in 38, and up to 80 in 101 and 86.
- `hyp1f1` for a < b < 0 and at infinity.
- `assoc_legendre_p` at 1 and -1, normalised Legendre functions and spherical harmonics from degree 646 on, `lqn` and `lqmn` below -1.

## How it was checked

### Gamma, beta, errors, distributions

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

### Bessel, elliptic, hypergeometric, orthogonal

scipy 1.18.1's own tests ran with a recorder around the functions, and more calls were made to reach every option and the edges. Each function has at least 10 calls.

| | scipy's tests | own cases |
| --- | --- | --- |
| recorded | 9,019 | 20,443 |
| same | 7,114 | 20,157 |
| scipy is wrong | 11 | 286 |
| functions of the part above | 1,894 | 0 |
| different | 0 | 0 |

"Same" is 9 digits. The check allows more for these:

| | allowed | why |
| --- | --- | --- |
| `jn` `jv` `yv` `jvp` `yvp` `hankel2` `hankel2e`, `mathieu_modcem1` `modcem2` `modsem1` `modsem2` | 2e-15 absolute | next to a zero |
| `pbvv` | 1e-7 | scipy's C++ moves by 6.7e-8 with the compiler's fused multiply-add |
| `pro_rad1`, `pro_rad1_cv` | 1e-5 | the same, by 8.4e-6 |

Where scipy is wrong the check compares with the right answer in [`truth.blood`](../special_b_check/truth.blood) and [`truth_more.blood`](../special_b_check/truth_more.blood): sums with 400 digits, Wronskians, Taylor series at the ends. 1,589 of the calls are kept as tests in [`special_b_check`](../special_b_check).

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

The rest: nanoseconds for one call, the best of five runs over many arguments, one core, Apple Silicon. scipy got its arguments as one array.

| | Blood | scipy |
| --- | --- | --- |
| `j0` | 32 | 21 |
| `jv(2.5, x)` | 544 | 621 |
| `jv(2.5, z)`, complex | 723 | 851 |
| `kv(1.3, x)` | 385 | 590 |
| `airy` | 172 | 202 |
| `ellipk` | 19 | 14 |
| `ellipkinc` | 173 | 115 |
| `exp1` | 253 | 324 |
| `expn(3, x)` | 477 | 280 |
| `hyp1f1` | 364 | 156 |
| `hyp2f1` | 288 | 369 |
| `lambertw` | 599 | 476 |
| `eval_legendre(20, x)` | 68 | 47 |
| `sph_harm_y(20, 5, ...)` | 174 | 1,026 |
| `struve(1.5, x)` | 1,808 | 5,933 |
| `wright_bessel` | 4,701 | 2,304 |
| `pro_rad1` | 14,848 | 22,778 |
| `roots_legendre(10)` | 11,207 | 46,410 |
| `roots_legendre(100)` | 810,000 | 403,000 |
| `roots_legendre(1000)` | 71,000,000 | 35,000,000 |
| `roots_hermite(1000)` | 2,330,000 | 4,500,000 |
| `jn_zeros(3, 100)` | 2,470,000 | 1,920,000 |

Of the 66 timings the slowest against scipy are `hyp1f1` with 2.3 to 2.8 times its time and the `roots_` functions for 100 roots and more with about twice.

## What is not here

- `errstate`, `geterr`, `seterr`, `SpecialFunctionWarning` and `SpecialFunctionError`
- `float32` as a type of its own.
- The second names of `roots_*`: `p_roots`, `t_roots` and so on.
- Full digits everywhere. `hyp1f1` with b between two negative whole numbers can lose them for large parameters, as scipy's does: `hyp1f1(-83, -43.4695, 16.694)`. `hyp2f1` with parameters beyond 40 can be wrong altogether, by any factor and without a warning: `hyp2f1(61.8, -79.22, -5.007, 0.816)`. That is rarer than in scipy, but not in the same places: of 9,200 calls that scipy gets right, 94 are off here. `obl_rad2` near x = 1.5 has 4 digits for some orders, such as m = 4, n = 6, c = 0.5.

The code follows scipy, and with it Cephes, AMOS, Boost.Math, the Faddeeva package and others. Their licences are in [`LICENSE`](LICENSE).
