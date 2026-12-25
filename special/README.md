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

In these places the two differ, and a computation with more digits agrees with this package:

- `pro_rad2`, `obl_rad2` and the modified Mathieu functions of high order. The check is their Wronskian.
- `hyp1f1`, `hyp0f1`, `hyp2f1`, `hyperu`, `besselpoly`, the parabolic cylinder functions, `gammaln` next to 1 and 2, and the `eval_` functions of a degree that is not whole. The table below tells how often.
- `hyp1f1` for a < b < 0 and at infinity.
- `assoc_legendre_p` at 1 and -1, normalised Legendre functions and spherical harmonics from degree 646 on, `lqn` and `lqmn` below -1.

Random calls, many of them with large parameters, against mpmath with 70 digits or more. "Off" is by more than 1e-9 of the value, or `nan`:

| | Calls | scipy off | Off here |
| --- | --- | --- | --- |
| `hyp1f1` | 9,526 | 195 | 0 |
| `hyp0f1` | 2,316 | 843 | 0 |
| `hyp2f1`, parameters up to 40 | 2,382 | 663 | 0 |
| `hyp2f1`, parameters up to 80 | 1,965 | 901 | 23, of these 16 `nan` |
| `hyp2f1`, polynomials at 1 | 2,400 | 21 | 0 |
| `hyperu` | 2,400 | 260 | 0 |
| `besselpoly` | 2,400 | 1,320 | 0 |
| `pbdv` | 4,800 | 438 | 0 |
| `pbvv` | 4,800 | 610 | 0 |
| `pbdv_seq` | 4,800 | 498 | 0 |
| `pbvv_seq` | 4,800 | 1,033 | 0 |
| `gammaln`, most next to 1 and 2 | 2,400 | 546 | 0 |
| `eval_chebyt` | 2,400 | 462 | 0 |
| `eval_chebyu` | 2,400 | 453 | 0 |
| `eval_legendre` | 2,397 | 369 | 1 |
| `eval_gegenbauer` | 2,400 | 528 | 1 |
| `eval_jacobi` | 2,399 | 406 | 0 |
| `eval_genlaguerre` | 2,400 | 776 | 0 |

- `hyp2f1_complex` is as good as `hyp2f1` for a real argument below 1. For other arguments it is only a little better than scipy's: of 300 random calls with parameters up to 40, scipy was off in 51 and this package in 38, and up to 80 in 101 and 86.

## How it was checked

### Gamma, beta, errors, distributions

scipy 1.18.1's own tests ran with a recorder around the functions, and all functions got more cases, many at the edges of their domains. All the calls were made again here:

| | Calls | Same answer | Differs, judged for this package or left open | Not offered here | Different |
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
| same | 7,114 | 20,104 |
| differs, judged for this package | 11 | 339 |
| functions of the part above | 1,894 | 0 |
| different | 0 | 0 |

"Same" is 9 digits. The check allows more for these:

| | allowed | why |
| --- | --- | --- |
| `jn` `jv` `yv` `jvp` `yvp` `hankel2` `hankel2e`, `mathieu_modcem1` `modcem2` `modsem1` `modsem2`, `eval_chebyt` `eval_sh_chebyt` `eval_chebyc` `eval_chebys` | 2e-15 absolute | next to a zero |
| `pro_rad1`, `pro_rad1_cv` | 1e-5 | scipy's C++ moves by 8.4e-6 with the compiler's fused multiply-add |

Where they differ the check compares with the right answer in [`truth.blood`](../special_b_check/truth.blood) and [`truth_more.blood`](../special_b_check/truth_more.blood): sums with 400 digits, Wronskians, Taylor series at the ends. [`mpmath.txt`](../special_b_check/mpmath.txt) holds 900 more calls with mpmath's answers. 1,589 of the calls are kept as tests in [`special_b_check`](../special_b_check).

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
| `hyperu` | 2,730 | 27,800 |
| `pbdv` | 525 | 1,900 |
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
- Full digits everywhere. These gaps are known. In most of them scipy is wrong too:
  - `hyp2f1` with parameters beyond 40 can be off by more than 1e-9, gives `nan` where no way leaves four digits, and in one call near 65 it was `-inf` for 7.6e139. scipy gives a number there, right or wrong. `hyp2f1(61.8, -79.22031297, -5.00717189, 0.8162524625233253)` is off by 2.6e-8. Of 9,200 calls with the true answers, 24 are off or `nan` here.
  - `hyp1f1` for polynomials of a high degree with b below 0 can be `nan`: `hyp1f1(-180, -38.369, 7.022)`.
  - `hyperu` is `nan` where a is so close to a whole number below 0 that the digits of a do not fix the answer: `hyperu(-22.000000000000913, 23, 0.1614)`. For a below 0 it is also `nan` beyond a = -1e6 and b = 1e6.
  - `pbdv` and `pbvv` are `nan` for orders of 1e7 and more. The derivative of `pbdv` is off by 6e-9 where order and argument are both almost 0.
  - `hyp0f1_complex` is `nan` for v above 171.
  - `hyp2f1_complex` can be wrong for large parameters, see above. The complex `eval_` functions of a degree that is not whole use it.
  - `eval_legendre` and `eval_gegenbauer` of a degree that is not whole can be infinite where the value is above 1e298.
  - `binom(25286136.8, 29)` is off by 4e-8, in scipy too. The same goes for other large n that are not whole.
  - `jv` of an order below 0 that is not whole can be `inf` where it should be `-inf`: `jv(-55.5438, 3.2388e-6)`. The Hankel functions of a tiny complex argument and an order above 60 are `nan` where they are infinite.
  - `obl_rad2` near x = 1.5 has 4 digits for some orders, such as m = 4, n = 6, c = 0.5.

The code follows scipy, and with it Cephes, AMOS, Boost.Math, the Faddeeva package and others. Their licences are in [`LICENSE`](LICENSE).
