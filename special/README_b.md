# special: Bessel, elliptic, hypergeometric, orthogonal

The second half of `scipy.special`: Bessel, Airy, Kelvin and Struve functions, hypergeometric functions, elliptic integrals and functions, exponential integrals, Lambert's W, orthogonal polynomials with their roots and weights, Legendre functions and spherical harmonics, Mathieu, spheroidal and parabolic cylinder functions.

```blood
let ripple = special.jv(2.5, 1.0)
let radii = special.jn_zeros(0, 3)
let rule = special.roots_legendre(5)
let area = 0.0f64
for i in 0..5 { area += rule.w[i] * std.f64.exp(rule.x[i]) }
let p3 = special.legendre(3)
let y21 = special.sph_harm_y(2, 1, 0.5, 0.3)
let w = special.lambertw(fourier.Complex { re: 1.0, im: 0.0 })
let period = 4.0 * special.ellipk(0.25)
```

`area` is the integral of e^x from -1 to 1, and `p3.eval(0.5)` is -0.4375.

## What differs from scipy

- A function of one number takes and gives one `f64`. To fill an array, call it for each element. The `_all` functions take arrays.
- Complex arguments have functions of their own: `jv` and `jv_complex`, `hyp2f1` and `hyp2f1_complex`. The Hankel functions and `lambertw` are complex only.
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

scipy 1.18.1's own tests ran with a recorder around the functions, and more calls were made to reach every option and the edges. Each function has at least 10 calls.

| | scipy's tests | own cases |
| --- | --- | --- |
| recorded | 9,019 | 20,443 |
| same | 7,114 | 20,157 |
| scipy is wrong | 11 | 286 |
| not offered: names of the other half | 1,894 | 0 |
| different | 0 | 0 |

"Same" is 9 digits. The check allows more for these:

| | allowed | why |
| --- | --- | --- |
| `jn` `jv` `yv` `jvp` `yvp` `hankel2` `hankel2e`, `mathieu_modcem1` `modcem2` `modsem1` `modsem2` | 2e-15 absolute | next to a zero |
| `pbvv` | 1e-7 | scipy's C++ moves by 6.7e-8 with the compiler's fused multiply-add |
| `pro_rad1`, `pro_rad1_cv` | 1e-5 | the same, by 8.4e-6 |

Where scipy is wrong the check compares with the right answer in [`truth.blood`](../special_b_check/truth.blood) and [`truth_more.blood`](../special_b_check/truth_more.blood): sums with 400 digits, Wronskians, Taylor series at the ends. 1,589 of the calls are kept as tests in [`special_b_check`](../special_b_check).

## Speed

Nanoseconds for one call, the best of five runs over many arguments, one core, Apple Silicon. scipy got its arguments as one array.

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

- `float32` as a type of its own.
- The second names of `roots_*`: `p_roots`, `t_roots` and so on.
- Full digits everywhere. `hyp1f1` with b between two negative whole numbers can lose them for large parameters, as scipy's does: `hyp1f1(-83, -43.4695, 16.694)`. `hyp2f1` with parameters beyond 40 can too. `obl_rad2` near x = 1.5 has 4 digits for some orders, such as m = 4, n = 6, c = 0.5.
